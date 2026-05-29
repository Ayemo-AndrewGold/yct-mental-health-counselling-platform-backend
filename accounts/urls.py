from django.urls import path
from .views import RegisterView, LoginView, CreateCounsellorView, MeView, CounsellorListView, AppointmentView, AppointmentDetailView, UpdateProfileView, AdminAppointmentsView, AdminCounsellorsView, AdminStatsView, AdminStudentsView, AdminUsersView, CounsellorAppointmentsView, CounsellorStatsView, CounsellorStudentsView, MessagesView, MarkMessagesReadView

urlpatterns = [
  
  path('register/', RegisterView.as_view(), name='register'),
  path('login/', LoginView.as_view(), name='login'),
  path('create-counsellor/', CreateCounsellorView.as_view(), name='create-counsellor'),
  path('me/', MeView.as_view(), name='me'),
    path('me/update/', UpdateProfileView.as_view(), name='updated-profile'),
  path('counsellors/', CounsellorListView.as_view(), name='counsellors'),
  path('appointments/', AppointmentView.as_view(), name='appointments'),
  path('appointments/<int:pk>/', AppointmentDetailView.as_view(), name='appointment-detail'),
    path('admin/students/', AdminStudentsView.as_view(), name='admin-students'),
    path('admin/counsellors/', AdminCounsellorsView.as_view(), name='admin-counsellors'),
    path('admin/users/', AdminUsersView.as_view(), name='admin-users'),
    path('admin/appointments/', AdminAppointmentsView.as_view(), name='admin-appointments'),
    path('admin/stats/', AdminStatsView.as_view(), name='admin-stats'),
    path('admin/appointments/', AdminAppointmentsView.as_view(), name='admin-appointments'),
     path('counsellor/appointments/', CounsellorAppointmentsView.as_view(), name='counsellor-appointments'),
     path('counsellor/students/', CounsellorStudentsView.as_view(), name='counsellor-students'),
    path('counsellor/stats/', CounsellorStatsView.as_view(), name='counsellor-stats'),
    path('messages/', MessagesView.as_view(), name='messages'),
    path('messages/<int:user_id>/read/', MarkMessagesReadView.as_view(), name='mark-read'),
]