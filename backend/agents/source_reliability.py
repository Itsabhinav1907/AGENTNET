import pandas as pd
import ipaddress
from urllib.parse import urlsplit


class SourceReliabilityAnalyzer:
    """Analyze source evidence quality and provenance."""

    def extract_publisher(self, source_url: str) -> str | None:
        """Extract normalized publisher hostname."""

        if not isinstance(source_url, str) or not source_url.strip():
            return None

        try:
            parsed_url = urlsplit(source_url.strip())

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

            hostname = parsed_url.hostname

            if not hostname:
                return False

            # Reject whitespace in hostname
            if any(character.isspace() for character in hostname):
                return False

            # Validate IP addresses separately
            try:
                ipaddress.ip_address(hostname)
            except ValueError:
                # Validate DNS hostname
                hostname_ascii = hostname.rstrip(".").encode("idna").decode("ascii")

                if not hostname_ascii or len(hostname_ascii) > 253:
                    return False

                labels = hostname_ascii.split(".")

                for label in labels:
                    if (
                        not label
                        or len(label) > 63
                        or label.startswith("-")
                        or label.endswith("-")
                        or not all(
                            character.isalnum() or character == "-"
                            for character in label
                        )
                    ):
                        return False

            # Validate port
            _ = parsed_url.port

            return True

        except (ValueError, UnicodeError):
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

        publisher = self.extract_publisher(source_url)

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


    def assess_publisher_evidence_quality(self, findings: list[dict]) -> dict:
        """Calculate evidence quality scores for individual publishers."""

        publisher_findings = {}

        # Group findings by identifiable publisher
        for finding in findings:
            provenance = self.assess_provenance(finding)
            publisher = provenance["publisher"]

            if publisher is None:
                publisher = "unknown_publisher"

            publisher_findings.setdefault(publisher, []).append(finding)

        publisher_scores = {}

        for publisher, records in publisher_findings.items():

            completeness_scores = []
            provenance_scores = []

            for finding in records:
                completeness = self.assess_evidence_completeness(finding)
                provenance = self.assess_provenance(finding)

                completeness_scores.append(completeness["score"])

                provenance_scores.append(
                    100.0 if provenance["provenance_complete"] else 0.0
                )

            average_completeness = (
                sum(completeness_scores) / len(completeness_scores)
            )

            provenance_rate = (
                sum(provenance_scores) / len(provenance_scores)
            )

            # Group comparable findings by metric, unit and year
            comparable_groups = {}

            for finding in records:

                metric = finding.get("metric")
                unit = finding.get("unit")
                year = finding.get("year")
                value = finding.get("value")

                if (
                    not isinstance(metric, str)
                    or not metric.strip()
                    or not isinstance(unit, str)
                    or not unit.strip()
                    or year is None
                    or pd.isna(year)
                    or value is None
                    or pd.isna(value)
                ):
                    continue

                try:
                    numeric_value = float(value)
                except (TypeError, ValueError):
                    continue

                if not pd.notna(numeric_value) or abs(numeric_value) == float("inf"):
                    continue

                group_key = (
                    metric.strip().lower(),
                    unit.strip().lower(),
                    year
                )

                comparable_groups.setdefault(group_key, []).append(numeric_value)

            conflicting_groups = sum(
                1
                for values in comparable_groups.values()
                if len(set(values)) > 1
            )

            total_comparable_groups = len(comparable_groups)

            consistency_score = (
                100.0 * (
                    1 - conflicting_groups / total_comparable_groups
                )
                if total_comparable_groups > 0
                else 100.0
            )

            # Weighted evidence quality score
            quality_score = (
                0.5 * average_completeness
                + 0.3 * provenance_rate
                + 0.2 * consistency_score
            )

            publisher_scores[publisher] = {
                "quality_score": round(quality_score, 2),
                "average_completeness": round(average_completeness, 2),
                "provenance_rate": round(provenance_rate, 2),
                "consistency_score": round(consistency_score, 2),
                "conflicting_groups": conflicting_groups,
                "comparable_groups": total_comparable_groups,
                "finding_count": len(records)
            }

        return publisher_scores
