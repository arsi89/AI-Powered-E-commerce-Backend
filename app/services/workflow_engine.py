from typing import Dict, Any, List
from datetime import datetime
import logging
from app.models.workflow import Workflow, WorkflowExecution, TriggerTypeEnum, ActionTypeEnum
from app.models.order import Order, OrderStatusEnum
from app.models.product import Product

logger = logging.getLogger(__name__)

class WorkflowEngine:
    """
    Workflow automation engine
    Evaluates conditions and executes actions
    """
    
    @staticmethod
    async def evaluate_condition(condition: Dict[str, Any], data: Dict[str, Any]) -> bool:
        """
        Evaluate if a condition is met
        
        Supported operators: eq, ne, gt, gte, lt, lte, contains
        """
        if not condition:
            return True
        
        field = condition.get("field")
        operator = condition.get("operator", "eq")
        value = condition.get("value")
        
        if field not in data:
            return False
        
        data_value = data[field]
        
        if operator == "eq":
            return data_value == value
        elif operator == "ne":
            return data_value != value
        elif operator == "gt":
            return data_value > value
        elif operator == "gte":
            return data_value >= value
        elif operator == "lt":
            return data_value < value
        elif operator == "lte":
            return data_value <= value
        elif operator == "contains":
            return value in str(data_value)
        else:
            logger.warning(f"Unknown operator: {operator}")
            return False
    
    @staticmethod
    async def execute_action(action: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a single action
        """
        action_type = action.get("type")
        params = action.get("params", {})
        
        logger.info(f"Executing action: {action_type}")
        
        try:
            if action_type == ActionTypeEnum.SEND_EMAIL:
                return await WorkflowEngine._send_email(params, context)
            
            elif action_type == ActionTypeEnum.UPDATE_STATUS:
                return await WorkflowEngine._update_status(params, context)
            
            elif action_type == ActionTypeEnum.CREATE_REORDER:
                return await WorkflowEngine._create_reorder(params, context)
            
            elif action_type == ActionTypeEnum.NOTIFY_ADMIN:
                return await WorkflowEngine._notify_admin(params, context)
            
            elif action_type == ActionTypeEnum.UPDATE_PRIORITY:
                return await WorkflowEngine._update_priority(params, context)
            
            elif action_type == ActionTypeEnum.FLAG_FOR_REVIEW:
                return await WorkflowEngine._flag_for_review(params, context)
            
            else:
                return {
                    "success": False,
                    "message": f"Unknown action type: {action_type}"
                }
                
        except Exception as e:
            logger.error(f"Error executing action {action_type}: {e}")
            return {
                "success": False,
                "message": str(e)
            }
    
    # Action Implementations
    
    @staticmethod
    async def _send_email(params: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Send email notification (simulated)"""
        recipient = params.get("recipient", "admin@company.com")
        subject = params.get("subject", "Workflow Notification")
        
        logger.info(f"📧 Email sent to {recipient}: {subject}")
        
        # In production, integrate with email service (SendGrid, AWS SES, etc.)
        return {
            "success": True,
            "message": f"Email sent to {recipient}",
            "recipient": recipient
        }
    
    @staticmethod
    async def _update_status(params: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Update order status"""
        order_id = context.get("order_id")
        new_status = params.get("status")
        
        if not order_id or not new_status:
            return {"success": False, "message": "Missing order_id or status"}
        
        order = await Order.get(order_id)
        if not order:
            return {"success": False, "message": "Order not found"}
        
        order.status = OrderStatusEnum(new_status)
        order.updated_at = datetime.utcnow()
        await order.save()
        
        return {
            "success": True,
            "message": f"Order {order_id} status updated to {new_status}"
        }
    
    @staticmethod
    async def _create_reorder(params: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Create reorder for product"""
        product_id = context.get("product_id")
        quantity_multiplier = params.get("quantity_multiplier", 2)
        
        if not product_id:
            return {"success": False, "message": "Missing product_id"}
        
        product = await Product.get(product_id)
        if not product:
            return {"success": False, "message": "Product not found"}
        
        reorder_quantity = product.reorder_point * quantity_multiplier
        product.reorder_suggestion = f"Reorder {reorder_quantity} units - Automated by workflow"
        await product.save()
        
        logger.info(f"📦 Reorder created for {product.name}: {reorder_quantity} units")
        
        return {
            "success": True,
            "message": f"Reorder created for {product.name}",
            "quantity": reorder_quantity
        }
    
    @staticmethod
    async def _notify_admin(params: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Notify admin (simulated)"""
        message = params.get("message", "Workflow notification")
        priority = params.get("priority", "normal")
        
        logger.warning(f"🚨 Admin notification [{priority}]: {message}")
        
        # In production, integrate with Slack, Teams, SMS, etc.
        return {
            "success": True,
            "message": "Admin notified",
            "priority": priority
        }
    
    @staticmethod
    async def _update_priority(params: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Update order priority"""
        order_id = context.get("order_id")
        priority = params.get("priority", 5)
        
        if not order_id:
            return {"success": False, "message": "Missing order_id"}
        
        order = await Order.get(order_id)
        if not order:
            return {"success": False, "message": "Order not found"}
        
        order.priority_score = priority
        await order.save()
        
        return {
            "success": True,
            "message": f"Order priority updated to {priority}"
        }
    
    @staticmethod
    async def _flag_for_review(params: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Flag item for manual review"""
        item_type = params.get("item_type", "order")
        item_id = context.get("order_id") or context.get("product_id")
        reason = params.get("reason", "Manual review required")
        
        logger.warning(f"⚠️ {item_type} {item_id} flagged for review: {reason}")
        
        # In production, create review ticket, update dashboard, etc.
        return {
            "success": True,
            "message": f"{item_type} flagged for review",
            "reason": reason
        }
    
    @staticmethod
    async def execute_workflow(workflow: Workflow, trigger_data: Dict[str, Any]) -> WorkflowExecution:
        """
        Execute a complete workflow
        """
        start_time = datetime.utcnow()
        
        # Create execution record
        execution = WorkflowExecution(
            workflow_id=str(workflow.id),
            workflow_name=workflow.name,
            trigger_data=trigger_data,
            status="running"
        )
        await execution.insert()
        
        actions_executed = []
        
        try:
            # Check trigger conditions
            if workflow.trigger_conditions:
                condition_met = await WorkflowEngine.evaluate_condition(
                    workflow.trigger_conditions,
                    trigger_data
                )
                
                if not condition_met:
                    execution.status = "skipped"
                    execution.completed_at = datetime.utcnow()
                    execution.duration_seconds = (datetime.utcnow() - start_time).total_seconds()
                    await execution.save()
                    return execution
            
            # Execute all actions
            for action in workflow.actions:
                result = await WorkflowEngine.execute_action(action, trigger_data)
                actions_executed.append({
                    "action": action.get("type"),
                    "result": result
                })
            
            # Update execution record
            execution.actions_executed = actions_executed
            execution.status = "success"
            
            # Update workflow stats
            workflow.execution_count += 1
            workflow.last_execution = datetime.utcnow()
            workflow.last_execution_result = "success"
            await workflow.save()
            
        except Exception as e:
            logger.error(f"Workflow execution failed: {e}")
            execution.status = "failed"
            execution.error_message = str(e)
        
        # Finalize execution
        execution.completed_at = datetime.utcnow()
        execution.duration_seconds = (execution.completed_at - start_time).total_seconds()
        await execution.save()
        
        return execution
    
    @staticmethod
    async def trigger_workflows_by_type(
        trigger_type: TriggerTypeEnum, 
        trigger_data: Dict[str, Any]
    ) -> List[WorkflowExecution]:
        """
        Find and execute all active workflows for a trigger type
        """
        workflows = await Workflow.find(
            Workflow.trigger_type == trigger_type,
            Workflow.status == "active"
        ).to_list()
        
        executions = []
        for workflow in workflows:
            execution = await WorkflowEngine.execute_workflow(workflow, trigger_data)
            executions.append(execution)
        
        return executions