from django.urls import include, path
from rest_framework import routers

from api.views.achievmentViewSet import AchievementViewSet
from api.views.analyticsViewSet import AnalyticsView
from api.views.ormatChatView import OrmatChatView
from api.views.answerViewSet import AnswerViewSet
from api.views.articleFireWorks import ArticleFireWorksViewSet
from api.views.articleImageViewSet import ArticleImageViewSet
from api.views.articleViewSet import ArticleViewSet
from api.views.calculatedTestViewSet import CalculatedTestViewSet
from api.views.courseViewSet import CourseViewSet
from api.views.profileViewSet import ProfileViewSet
from api.views.questionImageViewSet import QuestionImageViewSet
from api.views.questionViewSet import QuestionViewSet
from api.views.studentGroupViewSet import StudentGroupViewSet
from api.views.testViewSet import TestViewSet
from api.views.theoryViewSet import TheoryViewSet
from api.views.theory_studentViewSet import TheoryAndStudentViewSet
from api.views.userAdminViewSet import UserAdminViewSet

router = routers.DefaultRouter() # upd
router.register(r'profiles', ProfileViewSet)
router.register(r'achievements', AchievementViewSet)
router.register(r'answers', AnswerViewSet)
router.register(r'questions', QuestionViewSet)
router.register(r'tests', TestViewSet)
router.register(r'articles', ArticleViewSet)
router.register(r'articlesFireWorks', ArticleFireWorksViewSet)
router.register(r'calculatedTests', CalculatedTestViewSet)
router.register(r'articleImages', ArticleImageViewSet)
router.register(r'questionImages', QuestionImageViewSet)
router.register(r'courses', CourseViewSet)
router.register(r'theories', TheoryViewSet)
router.register(r'theoryAndStudent', TheoryAndStudentViewSet)
router.register(r'studentGroups', StudentGroupViewSet)
router.register(r'users', UserAdminViewSet)

urlpatterns = [
    path('analytics/', AnalyticsView.as_view()),
    path('ormat/chat/', OrmatChatView.as_view()),
    path('', include(router.urls)),
]
