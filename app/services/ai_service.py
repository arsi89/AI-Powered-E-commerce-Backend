from openai import OpenAI
import requests
import json
import os
from typing import Dict, Any, List
import logging
from dotenv import load_dotenv
logger = logging.getLogger(__name__)

load_dotenv()
OPEN_API_KEY = os.getenv("OPENAI_API_KEY")  # Ensure the API key is set in environment variables

class AIAssistant:
    def __init__(self):
        # self.client = OpenAI(api_key=OPEN_API_KEY)
        # self.model = "gpt-5-nano"  # or "gpt-3.5-turbo" for faster/cheaper

        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=OPEN_API_KEY
            )
        self.model = "tngtech/deepseek-r1t2-chimera:free"
    async def analyze_inventory(self, inventory_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze inventory and provide AI recommendations
        
        Args:
            inventory_data: Dictionary containing inventory information
            
        Returns:
            Dictionary with insights, recommendations, and predicted actions
        """
        prompt = f"""You are an AI assistant for e-commerce inventory management.

Analyze this inventory data:
{json.dumps(inventory_data, indent=2)}

Provide your analysis in JSON format with these fields:
- insights: List of 1-3 key observations about the inventory

Respond ONLY with valid JSON, no additional text or markdown.
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert e-commerce inventory analyst. Always respond with valid JSON only."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"}  # Ensures JSON response
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
            
        except Exception as e:
            logger.error(f"AI inventory analysis error: {e}")
            return {
                "insights": ["AI analysis temporarily unavailable"],
                "recommendations": ["Please review inventory manually"],
                "predicted_actions": []
            }
    
    async def analyze_orders(self, order_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze order patterns and provide optimization suggestions
        
        Args:
            order_data: Dictionary containing order statistics
            
        Returns:
            Dictionary with insights and optimizations
        """
        prompt = f"""You are an AI assistant for e-commerce order management.

Analyze this order data:
{json.dumps(order_data, indent=2)}

Provide analysis in JSON format:
- insights: List of 1-3 key patterns and observations
- optimizations: List of 1-3 specific optimization recommendations

Focus on:
1. Order processing efficiency
2. Identifying bottlenecks
3. Delivery optimization opportunities
4. Customer satisfaction improvements

Respond ONLY with valid JSON.
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert e-commerce operations analyst. Always respond with valid JSON only."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
            
        except Exception as e:
            logger.error(f"AI order analysis error: {e}")
            return {
                "insights": ["AI analysis temporarily unavailable"],
                "optimizations": ["Please review orders manually"]
            }
    
    async def detect_fraud(self, order_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze order for potential fraud indicators
        
        Args:
            order_info: Order details to analyze
            
        Returns:
            Dictionary with fraud score, risk factors, and recommendation
        """
        prompt = f"""You are an AI fraud detection specialist for e-commerce.

Analyze this order for fraud indicators:
{json.dumps(order_info, indent=2)}

Provide analysis in JSON format:
- fraud_score: A number between 0.0 (no risk) and 1.0 (high risk)
- risk_factors: List of identified risk factors (empty list if none)
- recommendation: One of ["approve", "review", "reject"]
- explanation: Brief explanation of the assessment

Consider:
- Unusual order patterns
- High-value orders
- Email/address inconsistencies
- Quantity anomalies

Respond ONLY with valid JSON.
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert fraud detection AI. Always respond with valid JSON only."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            
            # Ensure fraud_score is within valid range
            if "fraud_score" in result:
                result["fraud_score"] = max(0.0, min(1.0, float(result["fraud_score"])))
            else:
                result["fraud_score"] = 0.5  # Default to medium risk if not provided
            
            return result
            
        except Exception as e:
            logger.error(f"AI fraud detection error: {e}")
            return {
                "fraud_score": 0.5,
                "risk_factors": ["Analysis unavailable"],
                "recommendation": "review",
                "explanation": "Manual review required due to AI service error"
            }
    
    async def predict_demand(self, product_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Predict future demand for a product
        
        Args:
            product_data: Product and historical sales data
            
        Returns:
            Dictionary with demand predictions
        """
        prompt = f"""You are an AI demand forecasting expert for e-commerce.

Analyze this product data and predict future demand:
{json.dumps(product_data, indent=2)}

Provide prediction in JSON format:
- predicted_monthly_demand: Integer number of units
- confidence: "high", "medium", or "low"
- seasonal_factors: List of seasonal considerations
- recommended_stock_level: Suggested inventory level

Respond ONLY with valid JSON.
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert demand forecasting AI. Always respond with valid JSON only."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
            
        except Exception as e:
            logger.error(f"AI demand prediction error: {e}")
            return {
                "predicted_monthly_demand": 0,
                "confidence": "low",
                "seasonal_factors": [],
                "recommended_stock_level": 0
            }