from urllib.parse import urlparse
import ipaddress

class PhishingDetector:
    def __init__(self, url: str):
        self.url = url
        self.parsed_url = urlparse(url)
        self.risk_score = 0
        self.reasons = []

    def _check_ip_address(self):
        """Checks if the domain is an IP address."""
        try:
            ipaddress.ip_address(self.parsed_url.hostname)
            self.risk_score += 20
            self.reasons.append("URL uses an IP address instead of a domain name.")
        except (ValueError, TypeError):
            pass # Not an IP address, which is good.

    def _check_suspicious_keywords(self):
        """Checks for common phishing keywords in the URL."""
        keywords = ['login', 'secure', 'account', 'update', 'verify', 'signin']
        for keyword in keywords:
            if keyword in self.url.lower():
                self.risk_score += 10
                self.reasons.append(f"URL contains suspicious keyword: '{keyword}'.")
                break # Only count the first keyword found

    def _check_subdomain_count(self):
        """Checks for an excessive number of subdomains."""
        if self.parsed_url.hostname:
            # Count the dots in the hostname
            if self.parsed_url.hostname.count('.') > 3:
                self.risk_score += 15
                self.reasons.append("URL has an excessive number of subdomains.")

    def _check_at_symbol(self):
        """Checks for the '@' symbol in the path or domain."""
        if '@' in self.url:
            self.risk_score += 20
            self.reasons.append("URL contains an '@' symbol, which can be used to obscure the real domain.")

    def _check_url_length(self):
        """Checks if the URL is unusually long."""
        if len(self.url) > 75:
            self.risk_score += 10
            self.reasons.append("URL is unusually long.")

    def analyze(self):
        """Runs all checks and returns a verdict."""
        self._check_ip_address()
        self._check_suspicious_keywords()
        self._check_subdomain_count()
        self._check_at_symbol()
        self._check_url_length()

        if self.risk_score >= 30:
            verdict = "PHISHING"
        elif self.risk_score >= 20:
            verdict = "SUSPICIOUS"
        else:
            verdict = "SAFE"
            
        return verdict, self.risk_score, self.reasons