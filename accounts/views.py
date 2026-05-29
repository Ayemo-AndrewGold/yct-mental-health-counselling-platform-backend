from rest_framework.views import APIView
from rest_framework.response import Response 
from rest_framework import status 
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from .serializers import RegisterSerializer, LoginSerializer, AppointmentSerializer, CounsellorPublicSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view, permission_classes
from .models import User, Appointment, Message
from django.db.models import Q



#-------TOKEN FOR USERS----------------------#
def get_tokens_for_user(user):
  refresh = RefreshToken.for_user(user)
  return {
    'refresh': str(refresh),
    'access': str(refresh.access_token),
  }
#-----------END TOKEN FOR USERS--------------#




#-------------REGISTER VIEW --------#
class RegisterView(APIView):
  def post(self, request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
      user = serializer.save()
      tokens = get_tokens_for_user(user)
      return Response({
        'message': 'Registration sucessful',
        'user':{
          'full_name': user.full_name,
          'email': user.email,
          'role': user.role,
        },
        'tokens': tokens
      }, status=status.HTTP_201_CREATED)
    
    print(serializer.errors)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
#---------END OF REGISTER VIEW---------#




#----------LoginView---------------------#
class LoginView(APIView):
  def post(self, request):
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
      identifier = serializer.validated_data['email']
      password = serializer.validated_data['password']

      user = None

      # Check if identifier is a matric number
      found = User.objects.filter(matric_number__iexact=identifier).first()
      
      if found:
          user = authenticate(request, username=found.email, password=password)
      else:
        # Fall back to email login
        user = authenticate(request, username=identifier, password=password)


      if user is not None:
        tokens = get_tokens_for_user(user)
        return Response({
          'message': 'Login successful',
          'user': {
            'full_name': user.full_name,
            'email': user.email,
            'role':user.role,
          },
          'tokens': tokens
        }, status=status.HTTP_200_OK)
      return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
#------END OF LOGINVIEW----------#
  


  

#-------COUNSELLORVIEW--------------#
class CreateCounsellorView(APIView):
  permission_classes = [IsAuthenticated]

  def post(self, request):
    #Only admin can create counsellors 
    if request.user.role != 'admin':
      return Response({'error': 'Unauthorized'}, status=status.HTTP_403_FORBIDDEN)
    
     # Create counsellor directly without email validation
    email    = request.data.get('email')
    full_name = request.data.get('full_name')
    password = request.data.get('password')

    if not email or not full_name or not password:
      return Response({'error': 'Email, full name and password are required'}, status=status.HTTP_400_BAD_REQUEST)
    
    if User.objects.filter(email=email).exists():
       return Response({'error': 'A user with this email already exists'}, status=status.HTTP_400_BAD_REQUEST)
    
    user = User.objects.create_user(
            email=email,
            full_name=full_name,
            password=password,
            role='counsellor',
        )
    
    return Response({
            'message': 'Counsellor created successfully',
            'user': {
                'full_name': user.full_name,
                'email':     user.email,
                'role':      user.role,
            }
        }, status=status.HTTP_201_CREATED)
    
#-----------COUNSELLORVIEW---------------#


#-----------MeView---------------#

class MeView(APIView):
  permission_classes = [IsAuthenticated]

  def get(self, request):
    user = request.user
    return Response({
      'id': user.id,
      'full_name': user.full_name,
      'email': user.email,
      'role': user.role,
      'matric_number': user.matric_number,
      'department': user.department,
      'level': user.level if hasattr(user, 'level') else None
    }, status=status.HTTP_200_OK)

    #-----------End of MeView---------------#

#----------------------CounsellorView-------------#

class CounsellorListView(APIView):
  permission_classes = [IsAuthenticated]

  def get(self, request):
    counsellors = User.objects.filter(role='counsellor')
    serializer = CounsellorPublicSerializer(counsellors, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)
#----------------------End of CounsellorView-------------#


    #----------------------AppointmentView-------------#

class AppointmentView(APIView):
  permission_classes = [IsAuthenticated]

  def get(self, request):
    #Students see their own appointments
    #Counsellors see their own appointments
    if request.user.role == 'student':
      appointments =Appointment.objects.filter(
        student=request.user
      ).order_by('date', 'time')
    elif request.user.role == 'counsellor':
      appointments = Appointment.objects.filter(
        counsellor=request.user
      ).order_by('date', 'time')
    else: 
      appointments = Appointment.objects.all().order_by('date', 'time')

    serializer = AppointmentSerializer(appointments, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)
  
  def post(self, request):
    if request.user.role != 'student':
            return Response(
                {'error': 'Only students can book appointments'},
                status=status.HTTP_403_FORBIDDEN
            )
    
    serializer = AppointmentSerializer(data=request.data)
    if serializer.is_valid():
      serializer.save(student=request.user)
      return Response(serializer.errors, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
  
class AppointmentDetailView(APIView):
  permission_classes = [IsAuthenticated]

  def patch(self, request, pk):
    try:
      appointment = Appointment.objects.get(pk=pk)
    except Appointment.DoesNotExist:
      return Response({'error': 'Appointment not found'}, status=status.HTTP_404_NOT_FOUND)
    
    serializer = AppointmentSerializer(appointment, data=request.data, partial=True)
    if serializer.is_valid():
      serializer.save()
      return Response(serializer.data, status=status.HTTP_400_BAD_REQUEST)
    
  def delete(self, request, pk):
    try: 
      appointment = Appointment.objects.get(pk=pk)
    except Appointment.DoesNotExist:
      return Response({'error': 'Appointment not found'}, status=status.HTTP_400_BAD_REQUEST)
    
    appointment.delete()
    return Response({'message': 'Appointment cancelled'}, status=status.HTTP_200_OK)
#----------------------End of AppointmentView-------------#

class UpdateProfileView(APIView):
  permission_classes = [IsAuthenticated]

  def patch(self, request):
    user = request.user 
    data = request.data 

    allowed_fields = ['full_name', 'matric_number', 'department', 'level']
    for field in allowed_fields:
      if field in data:
        setattr(user, field, data[field])

    # Handles password change 
    current_password = data.get('current_password')
    new_password = data.get('new_password')

    if current_password and new_password:
      if not user.check_password(current_password):
        return Response(
          {'error': 'Current password is not correct'}, status=status.HTTP_400_BAD_REQUEST
        )
      user.set_password(new_password)
    
    user.save()

    return Response({
      'message': 'Profile update successful',
      'user': {
        'full_name': user.full_name,
        'email': user.full_name,
        'role': user.role,
        'matric_number': user.matric_number,
        'department': user.department,
        'leve': user.level if hasattr(user, 'level') else None
      }
    }, status=status.HTTP_200_OK)
  
class AdminStudentsView(APIView):
  permission_classes = [IsAuthenticated]

  def get(self, request):
      if request.user.role != 'admin':
          return Response({'error': 'Unauthorized'}, status=status.HTTP_403_FORBIDDEN) 

      students = User.objects.filter(role='student').order_by('-date_joined')
      data = [{
            'id': s.id,
            'full_name': s.full_name,
            'email': s.email,
            'matric_number': s.matric_number,
            'department': s.department,
            'level': s.level if hasattr(s, 'level') else None,
            'date_joined': s.date_joined.strftime('%b %d, %Y'),
            'is_active': s.is_active,
      } for s in students]
      return Response(data, status=status.HTTP_200_OK)
 

class AdminCounsellorsView(APIView):
  permission_classes =[IsAuthenticated]

  def get(self, request):
      if request.user.role != 'admin':
          return Response({'error': 'Unauthorized'}, status=status.HTTP_403_FORBIDDEN)
      
      counsellors = User.objects.filter(role='counsellor').order_by('-date_joined')
      data = [{
            'id': c.id,
            'full_name': c.full_name,
            'email': c.email,
            'date_joined': c.date_joined.strftime('%b %d, %Y'),
            'is_active': c.is_active,
      } for c in counsellors]
      return Response(data, status=status.HTTP_200_OK)

class AdminUsersView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role != 'admin':
            return Response({'error': 'Unauthorized'}, status=status.HTTP_403_FORBIDDEN)

        users = User.objects.all().order_by('-date_joined')
        data = [{
            'id':  u.id,
            'full_name': u.full_name,
            'email': u.email,
            'role': u.role,
            'matric_number': u.matric_number,
            'department': u.department,
            'date_joined': u.date_joined.strftime('%b %d, %Y'),
            'is_active': u.is_active,
        } for u in users]
        return Response(data, status=status.HTTP_200_OK)
    

class AdminAppointmentsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role != 'admin':
            return Response({'error': 'Unauthorized'}, status=status.HTTP_403_FORBIDDEN)

        appointments = Appointment.objects.all().order_by('-date')
        serializer = AppointmentSerializer(appointments, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
class AdminStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role != 'admin':
            return Response({'error': 'Unauthorized'}, status=status.HTTP_403_FORBIDDEN)

        return Response({
            'total_students':    User.objects.filter(role='student').count(),
            'total_counsellors': User.objects.filter(role='counsellor').count(),
            'total_appointments': Appointment.objects.count(),
            'pending_appointments': Appointment.objects.filter(status='Pending').count(),
            'confirmed_appointments': Appointment.objects.filter(status='Confirmed').count(),
            'completed_appointments': Appointment.objects.filter(status='Completed').count(),
        }, status=status.HTTP_200_OK)
    

    #----------------CounsellorAppointmentsView(APIVIEW)---

class CounsellorAppointmentsView(APIView):
   permission_classes = [IsAuthenticated]

   def get(self, request):
      if request.user.role != 'counsellor':
         return Response({'error': 'Unauthorized'}, status=status.HTTP_403_FORBIDDEN)
      appointments = Appointment.objects.filter(
            counsellor=request.user
        ).order_by('date', 'time')
      
      serializer = AppointmentSerializer(appointments, many=True)
      return Response(serializer.data, status=status.HTTP_200_OK)
   
class CounsellorStudentsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role != 'counsellor':
            return Response({'error': 'Unauthorized'}, status=status.HTTP_403_FORBIDDEN)
        
        # Get all students who have booked with this counsellor
        student_ids = Appointment.objects.filter(
            counsellor=request.user
        ).values_list('student', flat=True).distinct()

        students = User.objects.filter(id__in=student_ids)

        data = [{
            'id':            s.id,
            'full_name':     s.full_name,
            'email':         s.email,
            'matric_number': s.matric_number,
            'department':    s.department,
            'level':         s.level if hasattr(s, 'level') else None,
            'is_active':     s.is_active,
        } for s in students]

        return Response(data, status=status.HTTP_200_OK)

class CounsellorStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role != 'counsellor':
            return Response({'error': 'Unauthorized'}, status=status.HTTP_403_FORBIDDEN)
        
        appointments = Appointment.objects.filter(counsellor=request.user)

        return Response({
            'total_appointments': appointments.count(),
            'pending_appointments': appointments.filter(status='Pending').count(),
            'confirmed_appointments': appointments.filter(status='Confirmed').count(),
            'completed_appointments': appointments.filter(status='Completed').count(),
            'cancelled_appointments': appointments.filter(status='Cancelled').count(),
            'total_students': appointments.values('student').distinct().count(),
        }, status=status.HTTP_200_OK)
    
    
#--------------MessageView-------------#

class MessagesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        conversations = User.objects.filter(
            Q(sent_message__receiver=user) |      # ✅ sent_message, receiver
            Q(received_messages__sender=user)
        ).distinct()

        data = []
        for other_user in conversations:
            messages = Message.objects.filter(
                Q(sender=user, receiver=other_user) |
                Q(sender=other_user, receiver=user)
            ).order_by('created_at')              # ✅ fixed typo

            last_msg = messages.last()
            unread_count = messages.filter(receiver=user, read=False).count()

            data.append({
                'user_id': other_user.id,
                'full_name': other_user.full_name,
                'role': other_user.role,
                'unread': unread_count,
                'last_message': last_msg.text if last_msg else '',
                'last_time': last_msg.created_at.strftime('%I:%M %p') if last_msg else '',
                'messages': [{
                    'id': m.id,
                    'sender_id': m.sender.id,
                    'text': m.text,
                    'time': m.created_at.strftime('%a %I:%M %p'),
                    'read': m.read,
                } for m in messages],
            })

        return Response(data, status=status.HTTP_200_OK)  # ✅ outside the loop

    def post(self, request):                               # ✅ outside get, correct indent
        receiver_id = request.data.get('receiver_id')
        text = request.data.get('text')

        if not receiver_id or not text:
            return Response(
                {'error': 'receiver_id and text are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            receiver = User.objects.get(id=receiver_id)
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        message = Message.objects.create(
            sender=request.user,
            receiver=receiver,
            text=text,
        )

        return Response({
            'id': message.id,
            'sender_id': message.sender.id,
            'text': message.text,
            'time': message.created_at.strftime('%a %I:%M %p'),
            'read': message.read,
        }, status=status.HTTP_201_CREATED)

class MarkMessagesReadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, user_id):
        from django.db.models import Q
        Message.objects.filter(
            sender_id=user_id,
            receiver=request.user,
            read=False
        ).update(read=True)
        return Response({'message': 'Messages marked as read'}, status=status.HTTP_200_OK)