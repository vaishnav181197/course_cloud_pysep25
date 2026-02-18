from django.shortcuts import render,redirect
from django.urls import reverse_lazy,reverse
from django.views import View
from django.views.generic import TemplateView,CreateView,FormView,ListView,DetailView
from student.forms import *
from django.contrib.auth import authenticate,login,logout
from django.contrib import messages
from instructor.models import *
from student.models import *
import razorpay
from decouple import config
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache



#sign-in required decorator

def signin_required(fn):
    def inner(request,*args,**kwargs):
        if request.user.is_authenticated:
            return fn(request,*args,**kwargs)
        else:
            messages.warning(request,"Please Login First!!")
            return redirect('signin')
    return inner
            

decorators=[signin_required,never_cache]

# Create your views here.

RAZR_KEY_ID=config('RAZR_KEY_ID')

RAZR_SECRET_KEY=config('RAZR_SECRET_KEY')


class SignOutView(View):
    def get(self,request):
        logout(request)
        return redirect('signin')


class StudentCreationView(CreateView):
    template_name="student_registration.html"
    form_class=StudentCreationForm
    success_url=reverse_lazy("signin")

    def form_valid(self, form):
        messages.success(self.request,"User SignUp Successfull!!")
        return super().form_valid(form)
    
class StudentSignInView(FormView):
    template_name="student_login.html"
    form_class=StudentLoginForm

    def post(self,request):
        form_data=StudentLoginForm(data=request.POST)
        if form_data.is_valid():
            uname=form_data.cleaned_data.get("username")
            pswd=form_data.cleaned_data.get("password")
            user=authenticate(request,username=uname,password=pswd)
            if user:
                login(request,user)
                if user.role=="Student":
                    return redirect('home')
                elif user.role=="Instructor":
                    return redirect(reverse("admin:index"))
            else:
                messages.warning(request,"Invalid Credentials")
                return redirect('signin')
        messages.error(request,"Invalid Form Data!!")
        return render(request,"student_login.html",{"form":form_data})


@method_decorator(decorators,name="dispatch")
class HomeView(View):
    def get(self,request):
        allcourses_qs=Course.objects.all()
        purchases=Order.objects.filter(student=request.user,is_paid=True).values_list("course_object",flat=True)
        print(purchases)
        return render(request,"home.html",{"data":allcourses_qs,"purchased_courses":purchases})


@method_decorator(decorators,name="dispatch")
class CourseDetailsView(DetailView):
    template_name="courseDetails.html"
    queryset=Course.objects.all()
    context_object_name="course"


@method_decorator(decorators,name="dispatch")
class AddtoCartView(View):
    def get(self,request,**kwargs):
        cid=kwargs.get('pk')
        course=Course.objects.get(id=cid)
        user=request.user
        try:
            Cart.objects.get_or_create(course_object=course,user_object=user)
            return redirect('home')
        except Exception as e:
            print(e)
            # print("Already Added to Cart")
            messages.info(request,"Course Already Added to Cart!!")
            return redirect('course',pk=cid)

@method_decorator(decorators,name="dispatch")
class CartSummeryView(View):
    def get(self,request):
        qs=Cart.objects.filter(user_object=request.user)
        cart_total=0
        for i in qs:
            cart_total+=i.course_object.price
        return render(request,"cartsummery.html",{"data":qs,"cart_total":cart_total})
    
    
@method_decorator(decorators,name="dispatch")
class RemoveFromCartView(View):
    def get(self,request,**kwargs):
        cart_id=kwargs.get('pk')
        Cart.objects.get(id=cart_id).delete()
        return redirect('cart')
    
    
@method_decorator(decorators,name="dispatch")
class PlaceOrderView(View):
    def get(self,request):
       qs=Cart.objects.filter(user_object=request.user) 
       student=request.user
       cart_total=0
       for i in qs:
            cart_total+=i.course_object.price
       order=Order.objects.create(student=student,total=cart_total)
       for i in qs:
           order.course_object.add(i.course_object)
       qs.delete()
       if cart_total>0:
           #authenticate
           client = razorpay.Client(auth=(RAZR_KEY_ID, RAZR_SECRET_KEY))
           #payment-order creation
           data = { "amount": int(cart_total), "currency": "INR", "receipt": "order_rcptid_11" }
           payment = client.order.create(data=data)
           print(payment,"++++++++")
           order.razr_pay_order_id=payment.get('id')
           order.save()
           context={
               "razr_key_id":RAZR_KEY_ID,
               "amount":int(cart_total)*100,
               "razr_pay_id":payment.get('id')
           }
           return render(request,"payment.html",{"data":context})
       elif cart_total==0:
           order.is_paid=True
           order.save()
           return redirect('home')
           
       return redirect('home')
   
from django.views.decorators.csrf import csrf_exempt  
   
@method_decorator(csrf_exempt,name="dispatch")
class PaymentVerify(View):
    def post(self,request):
        print(request.POST,"========================")
        client = razorpay.Client(auth=(RAZR_KEY_ID, RAZR_SECRET_KEY))
        try:
            client.utility.verify_payment_signature(request.POST)
            razr_pay_order_id=request.POST.get('razorpay_order_id')
            order_instance=Order.objects.get(razr_pay_order_id=razr_pay_order_id)
            order_instance.is_paid=True
            order_instance.save()
        except:
            print("Failed")
        return redirect('home')

@method_decorator(decorators,name="dispatch")
class MyCoursesView(View):
    def get(self,request):
        qs=Order.objects.filter(student=request.user,is_paid=True)
        return render(request,"my-courses.html",{"courses":qs})    
    
@method_decorator(decorators,name="dispatch")
class ViewLessonView(View):
    def get(self,request,**kwargs):
        course=Course.objects.get(id=kwargs.get('pk'))
        query_params=request.GET # {"module":1,"lesson":2}
        module_id=query_params.get('module') if 'module' in query_params else Module.objects.filter(course_object=course).first().id
        module_object=Module.objects.get(id=module_id,course_object=course)
        lesson_id=query_params.get('lesson') if 'lesson' in query_params else Lesson.objects.filter(module_object=module_object).first().id
        lesson=Lesson.objects.get(id=lesson_id,module_object=module_object)
        print(module_id,"******")
        print(lesson_id,"******")
        
        # lesson_object=Lesson.objects.get(id=lesson_id,module_object=module_object)
        return render(request,"viewLesson.html",{"course":course,"lesson":lesson})
    