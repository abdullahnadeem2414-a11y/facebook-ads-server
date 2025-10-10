"""
Token Usage Tracker for OpenAI API calls
Tracks and reports token usage across the entire project
"""

import json
import time
from typing import Dict, List, Any
from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class TokenUsage:
    """Track token usage for a single API call"""
    timestamp: datetime
    model: str
    operation: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    cost_usd: float = 0.0
    details: str = ""

@dataclass
class TokenTracker:
    """Global token usage tracker"""
    usage_log: List[TokenUsage] = field(default_factory=list)
    
    def log_usage(self, model: str, operation: str, input_tokens: int, output_tokens: int, details: str = ""):
        """Log token usage for an API call"""
        total_tokens = input_tokens + output_tokens
        
        # Calculate cost based on model (approximate rates as of 2024)
        cost_per_1k_tokens = {
            "gpt-4o-mini": 0.00015,  # $0.15 per 1M input, $0.60 per 1M output
            "gpt-4o": 0.005,         # $5 per 1M input, $15 per 1M output  
            "gpt-3.5-turbo": 0.0005, # $0.50 per 1M input, $1.50 per 1M output
            "whisper-1": 0.006       # $0.006 per minute of audio
        }
        
        # Rough cost calculation (input/output rates vary, using average)
        base_cost = cost_per_1k_tokens.get(model, 0.001)
        cost_usd = (total_tokens / 1000) * base_cost
        
        usage = TokenUsage(
            timestamp=datetime.now(),
            model=model,
            operation=operation,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=total_tokens,
            cost_usd=cost_usd,
            details=details
        )
        
        self.usage_log.append(usage)
        print(f"🔢 Token Usage: {operation} | Model: {model} | Input: {input_tokens} | Output: {output_tokens} | Total: {total_tokens} | Cost: ${cost_usd:.4f}")
    
    def get_total_usage(self) -> Dict[str, Any]:
        """Get total token usage summary"""
        if not self.usage_log:
            return {"total_tokens": 0, "total_cost": 0.0, "operations": 0}
        
        total_tokens = sum(usage.total_tokens for usage in self.usage_log)
        total_cost = sum(usage.cost_usd for usage in self.usage_log)
        operations = len(self.usage_log)
        
        # Group by model
        model_usage = {}
        for usage in self.usage_log:
            if usage.model not in model_usage:
                model_usage[usage.model] = {"tokens": 0, "cost": 0.0, "calls": 0}
            model_usage[usage.model]["tokens"] += usage.total_tokens
            model_usage[usage.model]["cost"] += usage.cost_usd
            model_usage[usage.model]["calls"] += 1
        
        # Group by operation
        operation_usage = {}
        for usage in self.usage_log:
            if usage.operation not in operation_usage:
                operation_usage[usage.operation] = {"tokens": 0, "cost": 0.0, "calls": 0}
            operation_usage[usage.operation]["tokens"] += usage.total_tokens
            operation_usage[usage.operation]["cost"] += usage.cost_usd
            operation_usage[usage.operation]["calls"] += 1
        
        return {
            "total_tokens": total_tokens,
            "total_cost": total_cost,
            "operations": operations,
            "model_breakdown": model_usage,
            "operation_breakdown": operation_usage,
            "detailed_log": [
                {
                    "timestamp": usage.timestamp.isoformat(),
                    "model": usage.model,
                    "operation": usage.operation,
                    "input_tokens": usage.input_tokens,
                    "output_tokens": usage.output_tokens,
                    "total_tokens": usage.total_tokens,
                    "cost_usd": usage.cost_usd,
                    "details": usage.details
                }
                for usage in self.usage_log
            ]
        }
    
    def print_summary(self):
        """Print a formatted summary of token usage"""
        summary = self.get_total_usage()
        
        print("\n" + "="*60)
        print("🔢 OPENAI TOKEN USAGE SUMMARY")
        print("="*60)
        print(f"📊 Total Operations: {summary['operations']}")
        print(f"🔢 Total Tokens: {summary['total_tokens']:,}")
        print(f"💰 Total Cost: ${summary['total_cost']:.4f}")
        
        print(f"\n📈 Model Breakdown:")
        for model, data in summary['model_breakdown'].items():
            print(f"  • {model}: {data['tokens']:,} tokens (${data['cost']:.4f}) - {data['calls']} calls")
        
        print(f"\n🎯 Operation Breakdown:")
        for operation, data in summary['operation_breakdown'].items():
            print(f"  • {operation}: {data['tokens']:,} tokens (${data['cost']:.4f}) - {data['calls']} calls")
        
        print("="*60)
        
        return summary
    
    def save_report(self, filename: str = None):
        """Save detailed report to JSON file"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"token_usage_report_{timestamp}.json"
        
        summary = self.get_total_usage()
        with open(filename, 'w') as f:
            json.dump(summary, f, indent=2)
        
        print(f"📄 Token usage report saved to: {filename}")
        return filename

# Global token tracker instance
token_tracker = TokenTracker()

def track_openai_call(model: str, operation: str, response, details: str = ""):
    """Helper function to track OpenAI API calls"""
    try:
        # Extract token usage from response
        if hasattr(response, 'usage'):
            usage = response.usage
            token_tracker.log_usage(
                model=model,
                operation=operation,
                input_tokens=usage.prompt_tokens,
                output_tokens=usage.completion_tokens,
                details=details
            )
        else:
            # For audio transcriptions, estimate tokens
            estimated_tokens = len(details.split()) * 1.3  # Rough estimate
            token_tracker.log_usage(
                model=model,
                operation=operation,
                input_tokens=int(estimated_tokens),
                output_tokens=0,
                details=details[:100] + "..." if len(details) > 100 else details
            )
    except Exception as e:
        print(f"⚠️ Error tracking token usage: {e}")

def get_token_summary():
    """Get current token usage summary"""
    return token_tracker.get_total_usage()

def print_token_summary():
    """Print formatted token usage summary"""
    return token_tracker.print_summary()

def save_token_report(filename: str = None):
    """Save token usage report to file"""
    return token_tracker.save_report(filename)
