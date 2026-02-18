from django.urls import path
from student.views import *

urlpatterns=[
    path('signup',StudentCreationView.as_view(),name="signup"),
    path('student-home',HomeView.as_view(),name="home"),
    path('course-details/<int:pk>',CourseDetailsView.as_view(),name="course"),
    path('addtocart/<int:pk>',AddtoCartView.as_view(),name="addtocart"),
    path('cartsummery',CartSummeryView.as_view(),name="cart"),
    path('removefromcart/<int:pk>',RemoveFromCartView.as_view(),name="delcart"),
    path('order',PlaceOrderView.as_view(),name="order"),
    path('my-courses',MyCoursesView.as_view(),name="mycourses"),
    path('lessons/<int:pk>',ViewLessonView.as_view(),name="lessons"),
    path('pay-verify',PaymentVerify.as_view(),name="verifypay"),
    path('logout',SignOutView.as_view(),name="signout")
]