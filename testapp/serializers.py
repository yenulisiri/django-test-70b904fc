from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Calculation

class CalculationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calculation
        fields = '__all__'
        read_only_fields = ('result', 'operation', 'timestamp')

class CalculatorInputSerializer(serializers.Serializer):
    num1 = serializers.FloatField()
    num2 = serializers.FloatField()
    operation = serializers.ChoiceField(choices=['add', 'subtract', 'multiply', 'divide'])

    def validate(self, data):
        if data['operation'] == 'divide' and data['num2'] == 0:
            raise serializers.ValidationError("Division by zero is not allowed.")
        return data