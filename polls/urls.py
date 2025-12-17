from django.urls import path

from . import views


app_name = 'polls'
urlpatterns = [
    path('', views.IndexView.as_view(), name='index'),
    path('<int:pk>/', views.DetailView.as_view(), name='detail'),
    path('<int:pk>/results/', views.ResultsView.as_view(), name='results'),
    path('<int:question_id>/vote/', views.vote, name='vote'),
    # New API endpoints
    path('api/stats/<int:question_id>/', views.poll_statistics, name='poll_stats'),
    path('api/export/', views.export_poll_results, name='export_results'),
    path('api/trending/', views.get_trending_polls, name='trending'),
]
