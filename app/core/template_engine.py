class TemplateEngine:
    """Handles replacing placeholders in text with dynamic values."""
    
    @staticmethod
    def render(text, company="", hr_name="", role=""):
        """Replaces {Company}, {HR_Name}, and {Role} in the given text."""
        if not text:
            return ""
            
        rendered_text = text
        
        # Smart replacements for HR Name
        if hr_name:
            rendered_text = rendered_text.replace("{HR_Name}", hr_name)
        else:
            rendered_text = rendered_text.replace("Dear {HR_Name},", "Dear Hiring Manager,")
            rendered_text = rendered_text.replace("{HR_Name}", "Hiring Manager")
            
        # Smart replacements for Role
        if role:
            rendered_text = rendered_text.replace("{Role}", role)
        else:
            rendered_text = rendered_text.replace(" the {Role} position", " an open position")
            rendered_text = rendered_text.replace("the {Role} position", "an open position")
            rendered_text = rendered_text.replace("{Role}", "the position")
            
        # Company
        if company:
            rendered_text = rendered_text.replace("{Company}", company)
        else:
            rendered_text = rendered_text.replace(" at {Company}", "")
            rendered_text = rendered_text.replace("{Company}", "your company")
            
        return rendered_text
