# Irish Central Bank lending rules (2026) with Stress Testing & Buy-to-Let

def check_irish_rules(annual_inc, loan_amnt, property_value, is_first_time_buyer, 
                       joint_annual_inc=None, property_type="owner_occupied"):
    """
    Check if loan follows Irish Central Bank rules
    
    Parameters:
    - annual_inc: Primary applicant annual income in Euros
    - loan_amnt: Requested loan amount in Euros
    - property_value: Property purchase price/value in Euros
    - is_first_time_buyer: True/False
    - joint_annual_inc: Joint applicant income (optional)
    - property_type: "owner_occupied" or "buy_to_let"
    
    Returns:
    - passed: Boolean (True if all rules pass)
    - message: String with detailed results
    """
    
    # Calculate total income (joint if applicable)
    total_income = annual_inc
    if joint_annual_inc and joint_annual_inc > 0:
        total_income += joint_annual_inc
    
    # Calculate ratios
    lti = loan_amnt / total_income
    ltv = loan_amnt / property_value
    
    # Rule 1: Loan-to-Income (LTI) limits (stricter for buy-to-let)
    if property_type == "buy_to_let":
        lti_limit = 3.0  # Buy-to-let: max 3x income
    elif is_first_time_buyer:
        lti_limit = 4.0  # First time buyers: max 4x income
    else:
        lti_limit = 3.5  # Other buyers: max 3.5x income
    
    # Rule 2: Loan-to-Value (LTV) limits
    if property_type == "buy_to_let":
        ltv_limit = 0.70  # Buy-to-let: 30% deposit minimum
    elif is_first_time_buyer:
        ltv_limit = 0.90  # First time buyers: 10% deposit
    else:
        ltv_limit = 0.80  # Other buyers: 20% deposit
    
    # Rule 3: Minimum income check
    min_income = 20000
    
    # Rule 4: Buy-to-let specific - rental income coverage
    rental_coverage_ok = True
    rental_message = ""
    
    if property_type == "buy_to_let":
        # Assume rental income is 5-8% of property value annually
        est_rental_income = property_value * 0.06  # 6% yield assumption
        monthly_mortgage = (loan_amnt * 0.05) / 12  # Rough 5% interest rate
        rental_coverage = est_rental_income / 12 / monthly_mortgage if monthly_mortgage > 0 else 0
        
        if rental_coverage >= 1.25:
            rental_message = f"✅ Rental coverage: {rental_coverage:.1f}x (meets 1.25x requirement)"
            rental_coverage_ok = True
        else:
            rental_message = f"❌ Rental coverage: {rental_coverage:.1f}x (needs 1.25x minimum)"
            rental_coverage_ok = False
    
    checks_passed = []
    messages = []
    
    # Check minimum income
    if total_income >= min_income:
        if joint_annual_inc and joint_annual_inc > 0:
            messages.append(f"✅ Combined Income: €{total_income:,.0f} (meets minimum €{min_income:,.0f})")
        else:
            messages.append(f"✅ Income: €{total_income:,.0f} (meets minimum €{min_income:,.0f})")
        checks_passed.append(True)
    else:
        messages.append(f"❌ Income: €{total_income:,.0f} (below minimum €{min_income:,.0f})")
        checks_passed.append(False)
    
    # Check LTI
    if lti <= lti_limit:
        messages.append(f"✅ LTI: {lti:.2f}x (within {lti_limit}x limit)")
        checks_passed.append(True)
    else:
        messages.append(f"❌ LTI: {lti:.2f}x (exceeds {lti_limit}x limit)")
        checks_passed.append(False)
    
    # Check LTV
    if ltv <= ltv_limit:
        deposit_percent = (1 - ltv) * 100
        messages.append(f"✅ LTV: {ltv:.0%} (within {ltv_limit:.0%} limit - {deposit_percent:.0f}% deposit)")
        checks_passed.append(True)
    else:
        deposit_needed = (ltv - ltv_limit) * property_value
        messages.append(f"❌ LTV: {ltv:.0%} (exceeds {ltv_limit:.0%} limit - need €{deposit_needed:,.0f} more deposit)")
        checks_passed.append(False)
    
    # Buy-to-let rental coverage check
    if property_type == "buy_to_let":
        messages.append(rental_message)
        checks_passed.append(rental_coverage_ok)
    
    # Final decision
    if all(checks_passed):
        return True, "\n".join(messages)
    else:
        return False, "\n".join(messages)


def apply_stress_test(base_prob, unemployment_rate, interest_rate_rise=0, base_unemployment=4.5):
    """
    Apply macroeconomic stress to default probability
    
    Parameters:
    - base_prob: Original default probability (0 to 1)
    - unemployment_rate: Current or projected unemployment rate (%)
    - interest_rate_rise: How much interest rates have risen (%) 
    - base_unemployment: Baseline unemployment rate (default 4.5% for Ireland)
    
    Returns:
    - stressed_prob: Adjusted probability after stress
    - multiplier: How much risk increased
    """
    
    # Unemployment stress (each 1% increase = +15% risk)
    if unemployment_rate <= base_unemployment:
        unemployment_multiplier = 1.0
    else:
        excess = unemployment_rate - base_unemployment
        unemployment_multiplier = 1 + (excess * 0.15)
    
    # Interest rate stress (each 1% rise = +10% risk)
    interest_multiplier = 1 + (interest_rate_rise * 0.10)
    
    # Combined multiplier
    multiplier = unemployment_multiplier * interest_multiplier
    stressed_prob = min(base_prob * multiplier, 0.95)  # Cap at 95%
    
    return stressed_prob, multiplier


def get_stress_scenario(unemployment_rate, interest_rate_rise):
    """
    Return scenario description based on stress parameters
    """
    if unemployment_rate <= 5 and interest_rate_rise <= 0.5:
        return "🟢 Normal Economic Conditions", "Low"
    elif unemployment_rate <= 7 and interest_rate_rise <= 1.5:
        return "🟡 Mild Recession / COVID-like", "Moderate"
    elif unemployment_rate <= 10 or interest_rate_rise <= 3:
        return "🟠 Moderate Recession (2008-2009)", "High"
    else:
        return "🔴 Severe Recession / High Inflation", "Extreme"


def calculate_affordability(annual_inc, joint_annual_inc, loan_amnt, interest_rate=5, loan_term_years=30):
    """
    Calculate monthly affordability
    
    Returns monthly payment and debt-to-income ratio
    """
    total_income = annual_inc
    if joint_annual_inc and joint_annual_inc > 0:
        total_income += joint_annual_inc
    
    monthly_income = total_income / 12
    
    # Monthly mortgage payment (simplified)
    monthly_rate = interest_rate / 100 / 12
    num_payments = loan_term_years * 12
    
    if monthly_rate > 0:
        monthly_payment = loan_amnt * (monthly_rate * (1 + monthly_rate) ** num_payments) / ((1 + monthly_rate) ** num_payments - 1)
    else:
        monthly_payment = loan_amnt / num_payments
    
    dti = (monthly_payment / monthly_income) * 100
    
    # Affordability standard: DTI should be under 35%
    affordable = dti <= 35
    
    return monthly_payment, dti, affordable