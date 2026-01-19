from typing import List, Dict, Any
import logging
import re

from ..models import Transformation

logger = logging.getLogger(__name__)


class TransformationEngine:
    """Engine for applying transformations to data"""
    
    def apply(self, transformation: Transformation, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Apply a transformation to data"""
        if transformation.type == "mapping":
            return self._apply_mapping(transformation, data)
        elif transformation.type == "filter":
            return self._apply_filter(transformation, data)
        elif transformation.type == "calculate":
            return self._apply_calculate(transformation, data)
        elif transformation.type == "custom":
            return self._apply_custom_script(transformation, data)
        else:
            logger.warning(f"Unknown transformation type: {transformation.type}")
            return data
    
    def _apply_mapping(self, transformation: Transformation, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Apply field mapping transformation"""
        config = transformation.config or {}
        field_mapping = config.get("fields", {})
        
        if not field_mapping:
            return data
        
        result = []
        for record in data:
            mapped_record = {}
            for dest_field, source_field in field_mapping.items():
                if source_field in record:
                    mapped_record[dest_field] = record[source_field]
                elif "." in source_field:
                    # Handle nested fields
                    value = record
                    for key in source_field.split("."):
                        if isinstance(value, dict) and key in value:
                            value = value[key]
                        else:
                            value = None
                            break
                    if value is not None:
                        mapped_record[dest_field] = value
                else:
                    # Field not found, use default if specified
                    default_value = config.get("defaults", {}).get(dest_field)
                    if default_value is not None:
                        mapped_record[dest_field] = default_value
            
            # Keep unmapped fields if configured
            if config.get("keep_unmapped", False):
                for key, value in record.items():
                    if key not in [v for v in field_mapping.values()]:
                        mapped_record[key] = value
            
            result.append(mapped_record if mapped_record else record)
        
        return result
    
    def _apply_filter(self, transformation: Transformation, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Apply filter transformation"""
        config = transformation.config or {}
        conditions = config.get("conditions", [])
        
        if not conditions:
            return data
        
        result = []
        for record in data:
            matches = True
            for condition in conditions:
                field = condition.get("field")
                operator = condition.get("operator")
                value = condition.get("value")
                
                if not self._evaluate_condition(record, field, operator, value):
                    matches = False
                    break
            
            if matches:
                result.append(record)
        
        return result
    
    def _evaluate_condition(self, record: Dict[str, Any], field: str, operator: str, value: Any) -> bool:
        """Evaluate a single condition"""
        record_value = record.get(field)
        
        if operator == "equals":
            return record_value == value
        elif operator == "not_equals":
            return record_value != value
        elif operator == "greater_than":
            return record_value > value
        elif operator == "less_than":
            return record_value < value
        elif operator == "greater_equal":
            return record_value >= value
        elif operator == "less_equal":
            return record_value <= value
        elif operator == "contains":
            return value in str(record_value) if record_value else False
        elif operator == "not_contains":
            return value not in str(record_value) if record_value else True
        elif operator == "in":
            return record_value in value if isinstance(value, list) else False
        elif operator == "not_in":
            return record_value not in value if isinstance(value, list) else True
        elif operator == "is_null":
            return record_value is None
        elif operator == "is_not_null":
            return record_value is not None
        else:
            logger.warning(f"Unknown operator: {operator}")
            return True
    
    def _apply_calculate(self, transformation: Transformation, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Apply calculate transformation (add calculated fields)"""
        config = transformation.config or {}
        calculations = config.get("calculations", [])
        
        if not calculations:
            return data
        
        result = []
        for record in data:
            new_record = record.copy()
            for calc in calculations:
                field_name = calc.get("field")
                expression = calc.get("expression")
                
                if field_name and expression:
                    try:
                        # Simple expression evaluation (safe subset)
                        value = self._evaluate_expression(expression, record)
                        new_record[field_name] = value
                    except Exception as e:
                        logger.error(f"Error calculating field {field_name}: {e}")
            
            result.append(new_record)
        
        return result
    
    def _evaluate_expression(self, expression: str, record: Dict[str, Any]) -> Any:
        """Evaluate a simple mathematical expression with field references"""
        # Replace field references with values
        pattern = r'\$\{([^}]+)\}'
        
        def replace_field(match):
            field_path = match.group(1)
            value = record
            for key in field_path.split("."):
                if isinstance(value, dict) and key in value:
                    value = value[key]
                else:
                    return "0"
            return str(value) if value is not None else "0"
        
        # Replace field references
        expr = re.sub(pattern, replace_field, expression)
        
        # Evaluate safely (only basic math operations)
        allowed_chars = set("0123456789+-*/(). ")
        if all(c in allowed_chars for c in expr):
            try:
                return eval(expr)
            except:
                return 0
        else:
            raise ValueError("Expression contains invalid characters")
    
    def _apply_custom_script(self, transformation: Transformation, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Apply custom Python script transformation"""
        script_code = transformation.script_code
        
        if not script_code:
            return data
        
        # Sandboxed execution environment
        safe_builtins = {
            'len': len,
            'str': str,
            'int': int,
            'float': float,
            'bool': bool,
            'list': list,
            'dict': dict,
            'min': min,
            'max': max,
            'sum': sum,
            'abs': abs,
            'round': round,
        }
        
        # Create execution context
        exec_globals = {
            '__builtins__': safe_builtins,
            'data': data,
            'result': []
        }
        
        try:
            # Execute the script
            exec(script_code, exec_globals)
            
            # Get result from execution context
            result = exec_globals.get('result', data)
            
            if not isinstance(result, list):
                logger.warning("Custom script did not return a list, returning original data")
                return data
            
            return result
            
        except Exception as e:
            logger.error(f"Error executing custom script: {e}")
            return data

