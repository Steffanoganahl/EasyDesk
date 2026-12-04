
import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types


load_dotenv()


class GeminiService:

    def __init__(self):
        api_key = os.getenv('GEMINI_API_KEY')

        if not api_key:
            raise ValueError(
                'No se encontró la clave GEMINI_API_KEY.'
            )

        self.client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=30000,
                retry_options=types.HttpRetryOptions(
                    attempts=1
                )
            )
        )

    def generate_response(self, prompt):
        response = self.client.models.generate_content(
            model='gemini-3.5-flash-lite',
            contents=prompt
        )

        return response.text

    def analyze_ticket(self, title, description):

        prompt = f"""
        Analiza la siguiente solicitud de soporte.

        Título: {title}
        Descripción: {description}

        Devuelve exclusivamente un JSON válido con esta estructura:

        {{
            "category": "TECHNICAL, ADMINISTRATIVE, GENERAL u OTHER",
            "priority": "LOW, MEDIUM o HIGH",
            "summary": "Resumen breve del problema",
            "recommendation": "Recomendación de solución"
        }}

        Criterios:
        - TECHNICAL: problemas tecnológicos o informáticos.
        - ADMINISTRATIVE: trámites y gestiones administrativas.
        - GENERAL: consultas generales.
        - OTHER: solicitudes que no encajen en las anteriores.
        - LOW: impacto menor.
        - MEDIUM: impacto moderado.
        - HIGH: impacto importante o urgente.
        """

        response = self.generate_response(prompt)

        try:
            result = json.loads(response)

            allowed_categories = [
                'TECHNICAL',
                'ADMINISTRATIVE',
                'GENERAL',
                'OTHER'
            ]

            allowed_priorities = [
                'LOW',
                'MEDIUM',
                'HIGH'
            ]

            if result.get('category') not in allowed_categories:
                raise ValueError('Categoría no válida.')

            if result.get('priority') not in allowed_priorities:
                raise ValueError('Prioridad no válida.')

            if not isinstance(result.get('summary'), str):
                raise ValueError('Resumen no válido.')

            if not isinstance(result.get('recommendation'), str):
                raise ValueError('Recomendación no válida.')

            return result

        except (json.JSONDecodeError, TypeError, ValueError) as error:
            raise ValueError(
                'La respuesta de Gemini no cumple el formato esperado.'
            ) from error
