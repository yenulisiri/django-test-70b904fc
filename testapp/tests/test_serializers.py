from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer, CalculatorInputSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_calculation_serializer_valid_data(self):
        data = {
            'num1': 10.0,
            'num2': 5.0,
            'operation': '+',
            'result': 15.0
        }
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())

    def test_calculation_serializer_invalid_data(self):
        data = {
            'num1': 10.0,
            'num2': 5.0,
            'result': 15.0
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('operation', serializer.errors)

    def test_calculator_input_serializer_valid_data(self):
        data = {
            'num1': 10.0,
            'num2': 5.0,
            'operation': 'add'
        }
        serializer = CalculatorInputSerializer(data=data)
        self.assertTrue(serializer.is_valid())

    def test_calculator_input_serializer_invalid_data(self):
        data = {
            'num1': 10.0,
            'num2': 0.0,
            'operation': 'divide'
        }
        serializer = CalculatorInputSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)
        self.assertEqual(serializer.errors['non_field_errors'][0], "Division by zero is not allowed.")

    def test_calculator_input_serializer_invalid_operation(self):
        data = {
            'num1': 10.0,
            'num2': 5.0,
            'operation': 'invalid'
        }
        serializer = CalculatorInputSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('operation', serializer.errors)