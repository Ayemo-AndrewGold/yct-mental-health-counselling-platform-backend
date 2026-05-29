from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
# Create your models here.

class UserManager(BaseUserManager):

  def create_user(self, email, full_name, password=None, **extra_fields):
    if not email:
      raise ValueError('Email is requred')
    else:
      email = self.normalize_email(email)

    user = self.model(
      email=email,
      full_name=full_name,
      **extra_fields
    )

    user.set_password(password)

    user.save(using=self._db)
    return user
  def create_superuser(self, email, full_name, password=None, **extra_fields):

    extra_fields.setdefault('is_staff', True)
    extra_fields.setdefault('is_superuser', True)
    extra_fields.setdefault('is_active', True)
    extra_fields.setdefault('role', 'admin')

    return self.create_user(email, full_name, password, **extra_fields)

class User(AbstractUser):
  username = None

  ROLE_CHOICES = (
    ('student', 'Student'),
    ('counsellor', 'Counsellor'),
    ('admin', 'Admin')
  )

  full_name = models.CharField(max_length=200)
  email = models.EmailField(unique=True)
  role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
  matric_number = models.CharField(max_length=100, blank=True, null=True)
  department = models.CharField(max_length=225, blank=True, null=True)
  level = models.CharField(max_length=20, blank=True, null=True)

  USERNAME_FIELD = 'email'
  REQUIRED_FIELDS = [ 'full_name' ]

  objects = UserManager()

  def __str__(self):
    return self.email
  

 #-----------Appointment Model---------------#
class Appointment(models.Model):

  SESSION_TYPE_CHOICES = (
    ('Physical', 'Physical'),
    ('Video', 'Video'),
    ('Chat', 'Chat'),
  )

  STATUS_CHOICES = (
    ('Pending', 'Pending'),
    ('Confirmed', 'Confirmed'),
    ('Cancelled', 'Cancelled'),
    ('Completed', 'Completed'),
  )

  student = models.ForeignKey(
    User,
    on_delete=models.CASCADE,
    related_name='student_appointments'
  )

  counsellor = models.ForeignKey(
    User,
    on_delete=models.CASCADE,
    related_name='counsellor_appointments'
  )

  session_type = models.CharField(
    max_length=20,
    choices=SESSION_TYPE_CHOICES,
    default='Physical'
  )

  date = models.DateField()
  time = models.TimeField()
  duration = models.IntegerField(default=45)

  status = models.CharField(
    max_length=20,
    choices=STATUS_CHOICES,
    default='Pending'
  )

  note = models.TextField(blank=True, null=True)

  created_at = models.DateTimeField(auto_now_add=True)

  def __str__(self):
    return  f'{self.student.full_name} → {self.counsellor.full_name} on {self.date}'

 #-----------End Appointment Model---------------#


#--------------------Message Model ----------------#
class Message(models.Model):
  sender = models.ForeignKey(
    User,
    on_delete=models.CASCADE,
    related_name='sent_message'
  )

  receiver = models.ForeignKey(
    User,
    on_delete=models.CASCADE,
    related_name='received_messages'
  )

  text = models.TextField()
  read = models.BooleanField(default=False)
  created_at = models.DateTimeField(auto_now_add=True)

  def __str__(self):
    return f'{self.semder.full_name} → {self.receiver.full_name}'
  
  class Meta:
    ordering = ['created_at']
 