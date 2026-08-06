from django.urls import path
from . import views

urlpatterns = [
    # USER URLS
    path('', views.home, name='home'),
    path('user/', views.user_home, name='user_home'),
    path('adminpage/', views.admin_home, name='admin_home'),
    path('logout/', views.home, name='logout'),
    path('tickets/', views.tickets, name='tickets'),
    path('signup/', views.signup, name='signup'),
    path('signin/', views.signin, name='signin'),
    path('feedback/', views.feedback_page, name='feedback_page'),
    path("lost-found/", views.lost_found, name="lost_found"),
    path("lost-found/comment/<int:item_id>/", views.add_comment, name="add_comment"),
    path('payment/<int:booking_id>/', views.dummy_payment, name='dummy_payment'),
    path('success/<int:booking_id>/', views.ticket_success, name='ticket_success'),
    path("my_ticket/", views.my_ticket, name="my_ticket"),
    path("safety/", views.safety, name="safety"),
    path("quiz/play/", views.play_quiz, name="play_quiz"),
    path("quiz/ticket/", views.free_ticket, name="free_ticket"),
    # ADMIN URLS
    path("admin_login/", views.admin_login, name="admin_login"),
    path("admin_home/", views.admin_home, name="admin_home"),
    path("admin_logout/", views.admin_logout, name="admin_logout"),
    path("admin_lost_found/", views.admin_lost_found, name="admin_lost_found"),
    path("admin_tickets/", views.admin_tickets, name="admin_tickets"),
    path("verify_ticket/", views.verify_ticket, name="verify_ticket"),
    path("admin_rides/", views.admin_rides, name="admin_rides"),
    path("delete_ride/<int:ride_id>/", views.delete_ride, name="delete_ride"),
    path("quiz/manage/", views.manage_questions, name="manage_questions"),
    path('admin_feedbacks/', views.admin_feedbacks, name='admin_feedbacks'),  # admin page
    path('delete_feedback/<int:feedback_id>/', views.delete_feedback, name='delete_feedback'),
]