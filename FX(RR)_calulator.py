import sys
from typing import Dict, Any

class TradeRiskCalculator:
    def __init__(self, account_balance: float, risk_percentage: float, fee_percentage: float = 0.0):
        self.account_balance = account_balance
        self.risk_percentage = risk_percentage / 100.0
        self.fee_percentage = fee_percentage / 100.0
        self.max_risk_amount = self.account_balance * self.risk_percentage

    def calculate_trade(self, entry_price: float, stop_loss: float, target_price: float = None, is_long: bool = True) -> Dict[str, Any]:
        if entry_price <= 0 or stop_loss <= 0:
            raise ValueError("Entry price and stop loss must be greater than zero.")
            
        if is_long and stop_loss >= entry_price:
            raise ValueError("For long positions, stop loss must be below entry price.")
        elif not is_long and stop_loss <= entry_price:
            raise ValueError("For short positions, stop loss must be above entry price.")

        sl_distance = abs(entry_price - stop_loss)
        
        # Sizing and fee calculation
        risk_per_unit = sl_distance + ((entry_price + stop_loss) * self.fee_percentage)
        position_size = self.max_risk_amount / risk_per_unit
        position_value = position_size * entry_price
        
        result = {
            "Account Balance": self.account_balance,
            "Risk Percentage": self.risk_percentage * 100,
            "Max Risk Amount": self.max_risk_amount,
            "Position Size (Units)": position_size,
            "Position Value": position_value,
            "Leverage Required": position_value / self.account_balance,
            "Entry Price": entry_price,
            "Stop Loss": stop_loss,
            "Direction": "LONG" if is_long else "SHORT",
        }
        
        if target_price:
            tp_distance = abs(target_price - entry_price)
            expected_fees = position_size * (entry_price + target_price) * self.fee_percentage
            net_profit = (position_size * tp_distance) - expected_fees
            net_risk = self.max_risk_amount
            rr_ratio = net_profit / net_risk if net_risk > 0 else 0
            
            result["Target Price"] = target_price
            result["Net Profit"] = net_profit
            result["Risk/Reward Ratio"] = rr_ratio
        else:
            targets = {}
            for rr in [1, 1.5, 2, 3, 5]:
                required_profit_gross = (rr * self.max_risk_amount) + (position_size * entry_price * self.fee_percentage * 2) 
                tp_distance = required_profit_gross / position_size
                
                if is_long:
                    targets[f"1:{rr}"] = entry_price + tp_distance
                else:
                    targets[f"1:{rr}"] = entry_price - tp_distance
            result["Suggested Targets"] = targets

        return result

def print_results(results: Dict[str, Any]):
    print("\n" + "=" * 50)
    print("📈 TRADE RISK & REWARD ANALYSIS 📉".center(48))
    print("=" * 50)
    for key, value in results.items():
        if isinstance(value, float):
            print(f"| {key:.<30} {value:,.4f}")
        elif isinstance(value, dict):
            print(f"| {key}:")
            for k, v in value.items():
                print(f"|   {k:.<28} {v:,.4f}")
        else:
            print(f"| {key:.<30} {value}")
    print("=" * 50 + "\n")

def get_float_input(prompt: str, required: bool = True, default: float = None) -> float:
    while True:
        try:
            default_str = f" [{default}]" if default is not None else ""
            user_input = input(f"{prompt}{default_str}: ").strip()
            
            if not user_input and default is not None:
                return default
            if not user_input and not required:
                return None
            if not user_input and required:
                print("This field is required. Please enter a number.")
                continue
                
            return float(user_input)
        except ValueError:
            print("Invalid input. Please enter a valid number.")

def interactive_mode():
    print("=" * 50)
    print("💰 INTERACTIVE TRADE CALCULATOR 💰".center(48))
    print("=" * 50 + "\n")
    
    balance = get_float_input("Enter your total account balance ($)")
    risk = get_float_input("Enter your risk percentage per trade (e.g., 1 for 1%)", default=1.0)
    fee = get_float_input("Enter exchange fee % per side (e.g., 0.1 for 0.1%)", default=0.0)
    
    print("-" * 50)
    
    while True:
        direction_input = input("Are you going LONG or SHORT? [LONG]: ").strip().upper()
        if direction_input in ['LONG', 'L', '']:
            is_long = True
            break
        elif direction_input in ['SHORT', 'S']:
            is_long = False
            break
        else:
            print("Please enter LONG or SHORT.")
            
    entry = get_float_input("Enter your Entry Price")
    sl = get_float_input("Enter your Stop Loss Price")
    tp = get_float_input("Enter your Target/Take Profit Price (Press Enter to suggest targets)", required=False)

    calculator = TradeRiskCalculator(account_balance=balance, risk_percentage=risk, fee_percentage=fee)
    
    try:
        results = calculator.calculate_trade(
            entry_price=entry,
            stop_loss=sl,
            target_price=tp,
            is_long=is_long
        )
        print_results(results)
    except ValueError as e:
        print(f"\n❌ Error: {e}\n")

if __name__ == "__main__":
    try:
        while True:
            interactive_mode()
            
            # Ask if they want to calculate another trade
            again = input("Calculate another trade? (y/n) [n]: ").strip().lower()
            if again not in ['y', 'yes']:
                print("\nExiting Calculator. Happy Trading! 🚀\n")
                break
            print("\n" * 2)
            
    except KeyboardInterrupt:
        print("\n\nExiting Calculator. Happy Trading! 🚀\n")
        sys.exit(0)
