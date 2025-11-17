from django.urls import path

from . import views

urlpatterns = [path("index.html", views.index, name="index"),
               path("AdminLogin.html", views.AdminLogin, name="AdminLogin"),	      
               path("AdminLoginAction", views.AdminLoginAction, name="AdminLoginAction"),
               path("AddEmployeeAction", views.AddEmployeeAction, name="AddEmployeeAction"),
               path("AddEmployee.html", views.AddEmployee, name="AddEmployee"),
               path("AddStudentAction", views.AddStudentAction, name="AddStudentAction"),
               path("AddStudent.html", views.AddStudent, name="AddStudent"),
	       path("StudentLogin.html", views.StudentLogin, name="StudentLogin"),
	       path("StudentLoginAction", views.StudentLoginAction, name="StudentLoginAction"),
	       path("EmployeeLogin.html", views.EmployeeLogin, name="EmployeeLogin"),
               path("EmployeeLoginAction", views.EmployeeLoginAction, name="EmployeeLoginAction"),
	       path("ViewEmployees", views.ViewEmployees, name="ViewEmployees"),
               path("ViewPayments", views.ViewPayments, name="ViewPayments"),
	       path("ViewPaymentAction", views.ViewPaymentAction, name="ViewPaymentAction"),
	       path("UpdateFee", views.UpdateFee, name="UpdateFee"),
	       path("UpdateFeeAction", views.UpdateFeeAction, name="UpdateFeeAction"),
	       path("AcceptFee.html", views.AcceptFee, name="AcceptFee"),
	       path("AcceptFeeAction", views.AcceptFeeAction, name="AcceptFeeAction"),	       
	       path("ViewStudents", views.ViewStudents, name="ViewStudents"),
	       path("GenerateNoDue.html", views.GenerateNoDue, name="GenerateNoDue"),
	       path("GenerateNoDueAction", views.GenerateNoDueAction, name="GenerateNoDueAction"),	
	       path("Download", views.Download, name="Download"),	
]
