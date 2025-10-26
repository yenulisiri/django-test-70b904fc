from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import CalculationSerializer, CalculatorInputSerializer
from .models import Calculation

class CalculatorAPIView(APIView):
    """
    API endpoint for performing basic calculator operations.
    """
    result = 0.0  # Class-level variable to store the current result

    def post(self, request):
        """
        Performs a calculation based on the input data.
        """
        serializer = CalculatorInputSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            num1 = data['num1']
            num2 = data['num2']
            operation = data['operation']

            if operation == 'add':
                result = num1 + num2
                operator = '+'
            elif operation == 'subtract':
                result = num1 - num2
                operator = '-'
            elif operation == 'multiply':
                result = num1 * num2
                operator = '*'
            elif operation == 'divide':
                try:
                    result = num1 / num2
                    operator = '/'
                except ZeroDivisionError:
                    return Response({"error": "Division by zero is not allowed."}, status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({"error": "Invalid operation."}, status=status.HTTP_400_BAD_REQUEST)

            self.__class__.result = result  # Update class-level result
            calculation = Calculation(num1=num1, num2=num2, operation=operator, result=result)
            calculation.save()

            return Response({"result": result, "message": f"{num1} {operator} {num2} = {result}"}, status=status.HTTP_200_OK)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request):
         """
         Returns the current calculation result.
         """
         return Response({"current_result": self.__class__.result})

    def delete(self, request):
        """
        Resets the calculator state by setting the stored result to 0.0.
        """
        self.__class__.result = 0.0
        return Response({"message": "Calculator reset to 0.0"})

    def get_queryset(self):
        return Calculation.objects.all()


class CalculationHistoryAPIView(APIView):
    """
    API endpoint to get calculation history.
    """
    def get(self, request):
        calculations = Calculation.objects.all().order_by('-timestamp')
        serializer = CalculationSerializer(calculations, many=True)
        return Response(serializer.data)