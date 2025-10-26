from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import json

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)
        self.calculate_url = reverse('calculate')
        self.history_url = reverse('calculation-history')

    def test_calculator_api_view_post_add(self):
        data = {'num1': 10, 'num2': 5, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 15.0)

    def test_calculator_api_view_post_divide(self):
        data = {'num1': 7, 'num2': 2, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 3.5)

    def test_calculator_api_view_post_divide_by_zero(self):
        data = {'num1': 100, 'num2': 0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], "Division by zero is not allowed.")

    def test_calculator_api_view_post_invalid_operand_type(self):
         data = {'num1': 20, 'num2': "abc", 'operation': 'multiply'}
         response = self.client.post(self.calculate_url, data, format='json')
         self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
         self.assertIn('num2', response.data)

    def test_calculator_api_view_post_valid_integer_input(self):
        data = {'num1': 12345, 'num2': 0, 'operation': 'add'} #Operation must be provided even though num2 is unused
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 12345.0) #Result is float

        calculation = Calculation.objects.last()
        self.assertEqual(calculation.num1, 12345.0)  # Database stores as float
        self.assertEqual(calculation.num2, 0.0)  # Database stores as float
        self.assertEqual(calculation.operation, '+') # Operation string

    def test_calculator_api_view_post_valid_float_input(self):
        data = {'num1': 987.654, 'num2': 0, 'operation': 'add'} #Operation must be provided even though num2 is unused
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 987.654)

        calculation = Calculation.objects.last()
        self.assertEqual(calculation.num1, 987.654)  # Database stores as float
        self.assertEqual(calculation.num2, 0.0)
        self.assertEqual(calculation.operation, '+') # Operation string

    def test_calculator_api_view_post_reject_non_numeric_string(self):
        data = {'num1': "not_a_number", 'num2': 0, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)
        self.assertEqual(Calculation.objects.count(), 0) #No new calculation created

    def test_calculator_api_view_post_reject_null_input(self):
        data = {'num1': None, 'num2': 0, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)
        self.assertEqual(Calculation.objects.count(), 0) #No new calculation created

    def test_calculator_api_view_post_valid_integer_numeric_input(self):
        data = {'num1': 12345, 'num2': 0, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 12345.0)

        calculation = Calculation.objects.last()
        self.assertEqual(calculation.num1, 12345.0)
        self.assertEqual(calculation.num2, 0.0)
        self.assertEqual(calculation.operation, '+')

    def test_calculator_api_view_post_valid_decimal_numeric_input(self):
        data = {'num1': 3.14159, 'num2': 0, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 3.14159)

        calculation = Calculation.objects.last()
        self.assertEqual(calculation.num1, 3.14159)
        self.assertEqual(calculation.num2, 0.0)
        self.assertEqual(calculation.operation, '+')

    def test_calculator_api_view_post_reject_non_numeric_string_input(self):
        data = {'num1': 'invalid_string', 'num2': 0, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_calculator_api_view_process_addition_calculation(self):
        data = {'num1': 5, 'num2': 3, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 8.0)

    def test_calculator_api_view_process_multiplication_with_negative_operands(self):
        data = {'num1': -7, 'num2': 4, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -28.0)

    def test_calculator_api_view_reject_unsupported_calculation_operator(self):
        data = {'num1': 10, 'num2': 2, 'operation': '%'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('operation', response.data) #Validation errors, field is required

    def test_calculator_api_view_reject_missing_operand(self):
        data = {'operation': 'divide', 'num1': 15}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data) #num2 is required

    def test_calculator_api_view_reset(self):
        data = {'num1': 10, 'num2': 5, 'operation': 'add'}
        self.client.post(self.calculate_url, data, format='json')

        response = self.client.delete(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['current_result'], 0.0)  # Checks the calculator instance result

    def test_calculator_api_view_decimal_addition(self):
        data = {'num1': 10.25, 'num2': 5.75, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 16.0)

    def test_calculator_api_view_decimal_division(self):
        data = {'num1': 20.05, 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 10.025) #No rounding

    def test_calculator_api_view_reject_non_numeric_decimal_operands(self):
         data = {'num1': 10.25, 'num2': "invalid", 'operation': 'add'}
         response = self.client.post(self.calculate_url, data, format='json')
         self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
         self.assertIn('num2', response.data)

    def test_calculator_api_view_reject_division_by_zero_decimal(self):
        data = {'num1': 15.50, 'num2': 0.00, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], "Division by zero is not allowed.")

    def test_calculator_api_view_division_valid(self):
        data = {'num1': 10, 'num2': 2, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)

    def test_calculator_api_view_division_numerator_zero(self):
        data = {'num1': 0, 'num2': 5, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)

    def test_calculator_api_view_division_by_zero(self):
        data = {'num1': 10, 'num2': 0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], "Division by zero is not allowed.")

    def test_calculator_api_view_division_by_zero_float(self):
        data = {'num1': 7.5, 'num2': 0.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], "Division by zero is not allowed.")

    def test_calculation_history_api_view_get(self):
        data1 = {'num1': 10, 'num2': 5, 'operation': 'add'}
        self.client.post(self.calculate_url, data1, format='json')
        data2 = {'num1': 7, 'num2': 2, 'operation': 'divide'}
        self.client.post(self.calculate_url, data2, format='json')

        response = self.client.get(self.history_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)  # Check that there are 2 calculations in history

        self.assertEqual(response.data[0]['num1'], 7.0)
        self.assertEqual(response.data[1]['num1'], 10.0)