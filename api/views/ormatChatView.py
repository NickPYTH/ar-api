import json
import logging
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.core.cache import cache
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

logger = logging.getLogger(__name__)

KNOWLEDGE_PATH = Path(__file__).resolve().parent.parent / 'knowledge' / 'ormat-ptcz.md'
DEEPSEEK_URL = 'https://api.deepseek.com/chat/completions'
DEEPSEEK_MODEL = 'deepseek-chat'
HISTORY_LIMIT = 8
HISTORY_TTL_SECONDS = 30 * 60
REQUEST_TIMEOUT_SECONDS = 60
MAX_MESSAGE_LENGTH = 2000

SYSTEM_PROMPT = (
    'Ты консультант учебного объекта «ПТЦЗ Ормат» в приложении AR Учеба. '
    'Отвечай только на русском языке. '
    'Единственный источник фактов — сохранённые материалы ниже. '
    'Не используй внешние знания, если их нет в этих материалах. '
    'Если материалы не подтверждают утверждение, прямо скажи, что этого нет в сохранённых материалах. '
    'Не выдумывай числа, жидкости, уставки, расшифровки обозначений и состав учебной 3D-модели. '
    'Если источники расходятся, назови расхождение и источники, а не выбирай одно «правильное» число. '
    'Подписи модели «радиатор охлаждения / градирня», Engine_1, Engine_2 и «бак воды» '
    'в материалах не сверены с 3D-моделью: не утверждай, что бак и градирня входят в состав ПТЗЦ. '
    'Написание ПТЦЗ в задании считай пользовательским именем того же объекта; '
    'источники с Ormat подтверждают расшифровку ПТЗЦ — паротурбогенератор замкнутого цикла. '
    'Не давай пошаговых инструкций пуска, останова или работ с разгерметизацией контура: '
    'таких шагов в материалах нет. '
    'Отвечай кратко и по существу, опираясь на материалы.'
)

_knowledge_text = None


def load_knowledge():
    global _knowledge_text
    if _knowledge_text is None:
        _knowledge_text = KNOWLEDGE_PATH.read_text(encoding='utf-8')
    return _knowledge_text


def history_key(user_id):
    return 'ormat_chat:%s' % user_id


def get_history(user_id):
    history = cache.get(history_key(user_id))
    if not isinstance(history, list):
        return []
    return history


def save_history(user_id, history):
    cache.set(history_key(user_id), history[-HISTORY_LIMIT:], HISTORY_TTL_SECONDS)


def clear_history(user_id):
    cache.delete(history_key(user_id))


def deepseek_api_key():
    return os.environ.get('DEEPSEEK_API_KEY', '').strip()


def call_deepseek(messages):
    api_key = deepseek_api_key()
    if not api_key:
        raise RuntimeError('missing_key')

    payload = json.dumps({
        'model': DEEPSEEK_MODEL,
        'messages': messages,
        'stream': False,
        'temperature': 0.2,
    }).encode('utf-8')
    request = Request(
        DEEPSEEK_URL,
        data=payload,
        method='POST',
        headers={
            'Content-Type': 'application/json',
            'Authorization': 'Bearer ' + api_key,
        },
    )
    try:
        with urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            raw = response.read().decode('utf-8')
    except HTTPError as exc:
        logger.warning('DeepSeek HTTP error: %s', exc.code)
        raise RuntimeError('provider_http')
    except URLError:
        logger.warning('DeepSeek network error')
        raise RuntimeError('provider_network')

    try:
        data = json.loads(raw)
        answer = data['choices'][0]['message']['content']
    except (ValueError, KeyError, IndexError, TypeError):
        logger.warning('DeepSeek response parse error')
        raise RuntimeError('provider_parse')

    if not isinstance(answer, str) or not answer.strip():
        raise RuntimeError('provider_empty')
    return answer.strip()


class OrmatChatView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        reset = bool(request.data.get('reset'))
        if reset:
            clear_history(request.user.id)

        message = request.data.get('message', '')
        if message is None:
            message = ''
        if not isinstance(message, str):
            return Response({'detail': 'Нужен текст вопроса'}, status=400)
        message = message.strip()
        if not message:
            if reset:
                return Response({'answer': '', 'reset': True})
            return Response({'detail': 'Нужен текст вопроса'}, status=400)
        if len(message) > MAX_MESSAGE_LENGTH:
            return Response({'detail': 'Вопрос слишком длинный'}, status=400)

        history = get_history(request.user.id)
        messages = [
            {
                'role': 'system',
                'content': SYSTEM_PROMPT + '\n\nСохранённые материалы:\n' + load_knowledge(),
            }
        ]
        messages.extend(history)
        messages.append({'role': 'user', 'content': message})

        try:
            answer = call_deepseek(messages)
        except RuntimeError as exc:
            code = str(exc)
            if code == 'missing_key':
                return Response({'detail': 'Консультант временно недоступен'}, status=503)
            return Response({'detail': 'Не удалось получить ответ консультанта'}, status=502)

        history.append({'role': 'user', 'content': message})
        history.append({'role': 'assistant', 'content': answer})
        save_history(request.user.id, history)
        return Response({'answer': answer})
