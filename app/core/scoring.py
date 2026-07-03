from typing import List, Dict, Any
from .schemas import Asset, UserProfile, Vulnerability, SecurityControls

class SecurityAssessmentEngine:
    def evaluate_vulnerability_impact(self, vulnerabilities: List[Vulnerability]) -> float:
        """Sums the CVSS scores of all active vulnerabilities."""
        return sum(v.cvss_score for v in vulnerabilities)

    def evaluate_personnel_risk(self, users: List[UserProfile]) -> float:
        """Assigns penalty points for risky user behaviors."""
        total_penalty = 0.0
        for user in users:
            if not user.mfa_enabled:
                total_penalty += 15.0
            if user.password_age_days > 90:
                total_penalty += 10.0
            if user.failed_phishing_test:
                total_penalty += 10.0
        return total_penalty

    def audit_security_controls(self, controls: SecurityControls) -> float:
        """Evaluates missing controls and assigns penalties."""
        penalty = 0.0
        # Antivirus Coverage penalty: proportional
        penalty += (100.0 - controls.antivirus_coverage_percent) * 0.2
        
        if not controls.data_backup_enabled:
            penalty += 10.0
        if not controls.incident_response_plan_exists:
            penalty += 5.0
        if not controls.remote_work_policy_exists:
            penalty += 5.0
            
        return penalty

    def calculate_risk(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculates normalized risk score based on the data."""
        assets: List[Asset] = data['assets']
        users: List[UserProfile] = data['users']
        vulns: List[Vulnerability] = data['vulnerabilities']
        controls: SecurityControls = data['controls']

        raw_vuln_score = self.evaluate_vulnerability_impact(vulns)
        raw_user_score = self.evaluate_personnel_risk(users)
        control_gap_score = self.audit_security_controls(controls)

        asset_count = len(assets) if assets else 1
        user_count = len(users) if users else 1

        # Normalization
        vuln_density = raw_vuln_score / asset_count
        vuln_risk_component = min((vuln_density / 10.0) * 70.0, 70.0)

        user_density = raw_user_score / user_count
        user_risk_component = min((user_density / 30.0) * 30.0, 30.0)

        # Final Aggregation
        final_score = min(vuln_risk_component + user_risk_component + control_gap_score, 100.0)

        # Classification
        if final_score < 40:
            classification = "Low Risk"
        elif final_score < 75:
            classification = "Medium Risk"
        else:
            classification = "High Risk"

        return {
            "final_score": round(final_score, 2),
            "classification": classification,
            "components": {
                "vulnerability_risk": round(vuln_risk_component, 2),
                "personnel_risk": round(user_risk_component, 2),
                "control_gap": round(control_gap_score, 2)
            },
            "raw_metrics": {
                "raw_vuln_score": raw_vuln_score,
                "raw_user_score": raw_user_score,
                "asset_count": asset_count,
                "user_count": user_count
            }
        }
