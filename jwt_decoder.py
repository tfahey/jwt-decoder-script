#!/usr/bin/env python3
"""
JWT Decoder - Decode and inspect JSON Web Tokens from the command line.
"""

import sys
import json
import base64
import argparse
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, Optional, Tuple


class JWTDecoder:
    """Decode and analyze JWT tokens."""

    @staticmethod
    def decode(token: str) -> Tuple[Dict[str, Any], Dict[str, Any], str]:
        """
        Decode a JWT token into its components.

        Args:
            token: The JWT token string

        Returns:
            Tuple of (header, payload, signature)

        Raises:
            ValueError: If token format is invalid
        """
        parts = token.strip().split(".")
        if len(parts) != 3:
            raise ValueError("Invalid JWT format. Token must contain 3 parts separated by dots.")

        header, payload, signature = parts

        try:
            # Add padding if necessary
            header_decoded = JWTDecoder._decode_part(header)
            payload_decoded = JWTDecoder._decode_part(payload)
        except Exception as e:
            raise ValueError(f"Failed to decode token: {e}")

        return header_decoded, payload_decoded, signature

    @staticmethod
    def _decode_part(part: str) -> Dict[str, Any]:
        """Decode a base64url-encoded JWT part."""
        # Add padding
        padding = 4 - len(part) % 4
        if padding != 4:
            part += "=" * padding

        decoded = base64.urlsafe_b64decode(part)
        return json.loads(decoded)

    @staticmethod
    def get_expiration_info(payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract expiration information from payload.

        Returns:
            Dict with exp_timestamp, exp_date, is_expired, and time_remaining
        """
        if "exp" not in payload:
            return {
                "exp_timestamp": None,
                "exp_date": None,
                "is_expired": None,
                "time_remaining": None,
                "status": "No expiration set",
            }

        exp_timestamp = payload["exp"]
        exp_datetime = datetime.fromtimestamp(exp_timestamp, tz=timezone.utc)
        now = datetime.now(timezone.utc)
        is_expired = now > exp_datetime
        time_remaining = exp_datetime - now

        return {
            "exp_timestamp": exp_timestamp,
            "exp_date": exp_datetime.isoformat(),
            "is_expired": is_expired,
            "time_remaining": str(time_remaining) if time_remaining.total_seconds() > 0 else None,
            "status": "EXPIRED" if is_expired else "VALID",
        }

    @staticmethod
    def get_standard_claims(payload: Dict[str, Any]) -> Dict[str, Any]:
        """Extract standard JWT claims from payload."""
        standard_claims = {}
        standard_claim_keys = ["iss", "sub", "aud", "iat", "exp", "nbf", "jti"]

        for key in standard_claim_keys:
            if key in payload:
                value = payload[key]
                # Convert timestamps to human-readable format
                if key in ["iat", "exp", "nbf"] and isinstance(value, (int, float)):
                    dt = datetime.fromtimestamp(value, tz=timezone.utc)
                    standard_claims[key] = {
                        "timestamp": value,
                        "date": dt.isoformat(),
                    }
                else:
                    standard_claims[key] = value

        return standard_claims

    @staticmethod
    def format_output(
        header: Dict[str, Any],
        payload: Dict[str, Any],
        signature: str,
        show_all_claims: bool = True,
    ) -> str:
        """Format the decoded token for display."""
        output = []
        output.append("=" * 60)
        output.append("JWT DECODER")
        output.append("=" * 60)

        # Token status
        exp_info = JWTDecoder.get_expiration_info(payload)
        output.append(f"\nToken Status: {exp_info['status']}")

        if exp_info["exp_date"]:
            output.append(f"Expires: {exp_info['exp_date']}")
            if exp_info["time_remaining"]:
                output.append(f"Time Remaining: {exp_info['time_remaining']}")

        # Header
        output.append("\n" + "-" * 60)
        output.append("HEADER")
        output.append("-" * 60)
        output.append(json.dumps(header, indent=2))

        # Standard Claims
        standard_claims = JWTDecoder.get_standard_claims(payload)
        if standard_claims:
            output.append("\n" + "-" * 60)
            output.append("STANDARD CLAIMS")
            output.append("-" * 60)
            output.append(json.dumps(standard_claims, indent=2))

        # All Claims
        if show_all_claims:
            output.append("\n" + "-" * 60)
            output.append("ALL CLAIMS")
            output.append("-" * 60)
            output.append(json.dumps(payload, indent=2))

        # Signature (partial)
        output.append("\n" + "-" * 60)
        output.append("SIGNATURE")
        output.append("-" * 60)
        output.append(signature[:50] + "..." if len(signature) > 50 else signature)

        output.append("\n" + "=" * 60)

        return "\n".join(output)


def main():
    """Main entry point for the JWT decoder CLI."""
    parser = argparse.ArgumentParser(
        description="Decode and inspect JSON Web Tokens",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  jwt_decoder.py eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
  JWT_TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9... jwt_decoder.py
  jwt_decoder.py --token /path/to/token.txt
        """,
    )

    parser.add_argument("token", nargs="?", default=None, help="JWT token to decode")
    parser.add_argument(
        "-e",
        "--env",
        default="JWT_TOKEN",
        help="Environment variable to read token from (default: JWT_TOKEN)",
    )
    parser.add_argument(
        "-f",
        "--file",
        help="Read token from file",
    )
    parser.add_argument(
        "--no-all-claims",
        action="store_true",
        help="Hide all claims and only show standard claims",
    )

    args = parser.parse_args()

    # Determine token source
    token = None

    if args.token:
        token = args.token
    elif args.file:
        try:
            with open(args.file, "r") as f:
                token = f.read().strip()
        except FileNotFoundError:
            print(f"Error: File not found: {args.file}", file=sys.stderr)
            sys.exit(1)
        except Exception as e:
            print(f"Error reading file: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        # Try to read from environment variable
        import os

        token = os.environ.get(args.env)

    if not token:
        print("Error: No JWT token provided.", file=sys.stderr)
        print(
            f"Provide a token as a command-line argument, via {args.env} environment variable, or with --file.",
            file=sys.stderr,
        )
        parser.print_help(file=sys.stderr)
        sys.exit(1)

    # Decode and display
    try:
        header, payload, signature = JWTDecoder.decode(token)
        output = JWTDecoder.format_output(header, payload, signature, show_all_claims=not args.no_all_claims)
        print(output)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
