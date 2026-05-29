from rest_framework import serializers
from .models import User
import re
from .models import Appointment


#----------------------RegisterSerializer-------------
class RegisterSerializer(serializers.ModelSerializer):
  password = serializers.CharField(write_only=True)

  class Meta:
    model = User
    fields = ['full_name', 'email', 'password', 'role', 'matric_number', 'department', 'level']

  def validate_email(self, value):
    if not value.endswith('@yabatech.edu.ng'):
      raise serializers.ValidationError('Email must be a Yabatech email (@yabatech.edu.ng)')
    return value
  
  def validate_matric_number(self, value):
    pattern = r'^(FT|P)\/(ND|HND)\/\d{2}\/\d{7}$'
    if not re.match(pattern, value, re.IGNORECASE):
      raise serializers.ValidationError(
        'Invalid matric number format. Expected format: FT/ND/23/3210083 OR P/ND/23/3210083'
      )
    return value.upper()

  def create(self, validated_data):
    user = User.objects.create_user(
      email = validated_data['email'],
      full_name=validated_data['full_name'],
      password = validated_data['password'],
      role = validated_data.get('role', 'student'),
      matric_number = validated_data.get('matric_number', None),
      department = validated_data.get('department', None),
      level = validated_data.get('level', None),
    )
    return user
#----------------------End of RegisterSerializer-------------#


#----------------------LoginSerializer-------------#
class LoginSerializer(serializers.Serializer):
  email = serializers.CharField()
  password = serializers.CharField(write_only=True)
#----------------------End of LoginSerializer-------------

#----------------------AppointmentSerializer-------------#

class AppointmentSerializer(serializers.ModelSerializer):
  student_name = serializers.CharField(source='student.full_name', read_only=True)
  counsellor_name = serializers.CharField(source='counsellor.full_name', read_only=True)

  class Meta:
    model = Appointment
    fields = [
      'id', 'student', 'student_name', 'counsellor',
      'counsellor_name', 'session_type', 'date', 'time',
      'duration', 'status', 'note', 'created_at'
    ]
    read_only_fields = ['id', 'created_at', 'student']
#----------------------End AppointmentSerializer-------------#


#----------------------CounsellorSerializer-------------#
class CounsellorPublicSerializer(serializers.ModelSerializer):
  class Meta:
    model = User
    fields = ['id', 'full_name', 'email', 'department']

#----------------------End of CounsellorSerializer-------------#   



