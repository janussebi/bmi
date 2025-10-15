from flask import Flask, render_template, request

app = Flask(__name__)

class BMICalculator:
    @staticmethod
    def calculate_bmi(height, weight, unit_system='metric'):
        """
        Calculate BMI based on height and weight
        """
        try:
            if unit_system == 'metric':
                # Convert height from cm to meters
                height_m = height / 100
                bmi = weight / (height_m ** 2)
            else:  # imperial
                # Calculate BMI: (weight in pounds * 703) / (height in inches ^ 2)
                bmi = (weight * 703) / (height ** 2)
            
            return round(bmi, 1), BMICalculator.get_bmi_category(bmi)
        except ZeroDivisionError:
            return None, "Invalid input"

    @staticmethod
    def get_bmi_category(bmi):
        """Determine BMI category based on BMI value"""
        if bmi < 18.5:
            return "Underweight", "underweight"
        elif 18.5 <= bmi < 25:
            return "Normal weight", "normal"
        elif 25 <= bmi < 30:
            return "Overweight", "overweight"
        else:
            return "Obese", "obese"

    @staticmethod
    def get_scale_position(bmi):
        """Calculate position for scale marker (0-100%)"""
        if bmi <= 18.5:
            return (bmi / 18.5) * 25  # 0-25%
        elif bmi <= 25:
            return 25 + ((bmi - 18.5) / 6.5) * 25  # 25-50%
        elif bmi <= 30:
            return 50 + ((bmi - 25) / 5) * 25  # 50-75%
        else:
            return 75 + (min((bmi - 30) / 20, 1) * 25)  # 75-100%

@app.route('/', methods=['GET', 'POST'])
def index():
    # Default values
    bmi = None
    category = None
    category_class = None
    scale_position = 0
    unit_system = 'metric'
    form_data = {}
    
    if request.method == 'POST':
        unit_system = request.form.get('unit_system', 'metric')
        form_data = request.form
        
        try:
            if unit_system == 'metric':
                height = float(request.form.get('height', 0))
                weight = float(request.form.get('weight', 0))
                imperial_height = None
            else:
                feet = float(request.form.get('feet', 0))
                inches = float(request.form.get('inches', 0))
                pounds = float(request.form.get('pounds', 0))
                height = (feet * 12) + inches  # Convert to inches
                weight = pounds
                imperial_height = f"{int(feet)}'{int(inches)}\""
            
            # Validate inputs
            if height > 0 and weight > 0:
                bmi, (category, category_class) = BMICalculator.calculate_bmi(height, weight, unit_system)
                scale_position = BMICalculator.get_scale_position(bmi)
                
        except (ValueError, ZeroDivisionError):
            bmi = None
            category = "Invalid input"
            category_class = "error"
    
    return render_template('index.html',
                         bmi=bmi,
                         category=category,
                         category_class=category_class,
                         scale_position=scale_position,
                         unit_system=unit_system,
                         form_data=form_data)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)