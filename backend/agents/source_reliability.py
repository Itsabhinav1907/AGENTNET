import pandas as pd
from urllib.parse import urlsplit


class SourceReliabilityAnalyzer:
    """Analyze source evidence quality and provenance."""

    def extract_publisher(self, source_url: str) -> str | None:
        """Extract normalized publisher hostname."""

        if not isinstance(source_url, str) or not source_url.strip():
            return None

        try:
            parsed_url = urlsplit(source_url.strip())

            if parsed_url.scheme not in ("http", "https"):
                return None

            hostname = parsed_url.hostname

            if not hostname:
                return None

            return hostname.lower().removeprefix("www.")

        except ValueError:
            return None

    def is_valid_source_url(self, source_url: str) -> bool:
        """Check whether a source URL is structurally valid."""

        if not isinstance(source_url, str) or not source_url.strip():
            return False

        try:
            parsed_url = urlsplit(source_url.strip())

            if parsed_url.scheme not in ("http", "https"):
                return False

            if not parsed_url.hostname:
                return False

            if any(character.isspace() for character in parsed_url.hostname):
                return False

            _ = parsed_url.port

            return True

        except ValueError:
            return False

    def assess_evidence_completeness(self, finding: dict) -> dict:
        """Evaluate completeness of a research finding."""

        required_fields = [
            "metric",
            "value",
            "unit",
            "year",
            "source_url"
        ]

        missing_fields = []

        for field in required_fields:
            value = finding.get(field)

            is_missing = (
                value is None
                or (
                    isinstance(value, str)
                    and not value.strip()
                )
                or (
                    not isinstance(value, (str, list, tuple, dict))
                    and bool(pd.isna(value))
                )
            )

            if is_missing:
                missing_fields.append(field)

        total_fields = len(required_fields)
        available_fields = total_fields - len(missing_fields)

        completeness_score = (
            available_fields / total_fields
        ) * 100

        return {
            "score": round(completeness_score, 2),
            "available_fields": available_fields,
            "total_fields": total_fields,
            "missing_fields": missing_fields,
            "complete": len(missing_fields) == 0
        }


    def assess_provenance(self, finding: dict) -> dict:
        """Assess whether a research finding can be traced to its source."""

        source_url = finding.get("source_url")

        url_present = (
            isinstance(source_url, str)
            and bool(source_url.strip())
        )

        url_valid = self.is_valid_source_url(source_url)

        publisher = (
            self.extract_publisher(source_url)
            if url_valid else None
        )

        provenance_complete = (
            url_present
            and url_valid
            and publisher is not None
        )

        if not url_present:
            provenance_status = "missing"
        elif not url_valid:
            provenance_status = "invalid"
        else:
            provenance_status = "complete"

        return {
            "url_present": url_present,
            "url_valid": url_valid,
            "publisher": publisher,
            "provenance_complete": provenance_complete,
            "provenance_status": provenance_status
        }
