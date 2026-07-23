# JWT Decoder - Technical Documentation

## Overview

The JWT Decoder Script is a command-line utility written in Python that decodes JSON Web Tokens (JWTs) into their component parts and displays them in a human-readable format. The script uses only Python's standard library, making it lightweight and dependency-free.

## Architecture

### High-Level Flow

```
Input (CLI / Env Var / File)
    ↓
Token Validation
    ↓
Base64URL Decode (Header & Payload)
    ↓
JSON Parse
    ↓
Extract Claims & Metadata
    ↓
Calculate Expiration Status
    ↓
Format & Display Output
```

### Core Components

The implementation is organized around a single main class: `JWTDecoder`

#### 1. **JWTDecoder Class**

The `JWTDecoder` class contains all the decoding and analysis logic as static methods:

```python
class JWTDecoder:
    @staticmethod
    def decode(token: str) -> Tuple[Dict, Dict, str]
    @staticmethod
    def _decode_part(part: str) -> Dict
    @staticmethod
    def get_expiration_info(payload: Dict) -> Dict
    @staticmethod
    def get_standard_claims(payload: Dict) -> Dict
    @staticmethod
    def format_output(...) -> str
```

## JWT Format Parsing

### Token Structure

A JWT consists of three Base64URL-encoded parts separated by dots:

```
header.payload.signature
```

**Example:**
```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTU3ODkwIn0.dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U
```

### Part 1: Header

The header is a JSON object encoded in Base64URL containing:
- **alg**: Algorithm used to sign the token (e.g., "HS256", "RS256")
- **typ**: Token type, typically "JWT"

**Decoded Example:**
```json
{
  "alg": "HS256",
  "typ": "JWT"
}
```

### Part 2: Payload

The payload is a JSON object encoded in Base64URL containing claims:

**Standard Claims (RFC 7519):**
- **iss** (Issuer): The principal that issued the JWT
- **sub** (Subject): The subject of the JWT
- **aud** (Audience): The recipients the JWT is intended for
- **exp** (Expiration Time): UNIX timestamp when the token expires
- **iat** (Issued At): UNIX timestamp when the token was created
- **nbf** (Not Before): UNIX timestamp before which the token is not valid
- **jti** (JWT ID): Unique identifier for the JWT

**Custom Claims:** Any application-specific claims can be included.

**Decoded Example:**
```json
{
  "sub": "1234567890",
  "name": "John Doe",
  "iat": 1516239022,
  "exp": 1516326422
}
```

### Part 3: Signature

The signature is a cryptographic signature of the header and payload (not decoded by this tool). It's used to verify that the token hasn't been tampered with, but verification is not performed by this decoder.

## Implementation Details

### Base64URL Decoding (`_decode_part` method)

JWT uses Base64URL encoding, which differs from standard Base64:

```python
@staticmethod
def _decode_part(part: str) -> Dict[str, Any]:
    # Add padding
    padding = 4 - len(part) % 4
    if padding != 4:
        part += "=" * padding
    
    decoded = base64.urlsafe_b64decode(part)
    return json.loads(decoded)
```

**Key points:**
1. Base64URL uses `-` instead of `+` and `_` instead of `/`
2. Padding with `=` characters is optional in JWT, so we restore it
3. The `base64.urlsafe_b64decode()` function handles URL-safe decoding
4. The decoded bytes are parsed as JSON

**Why padding matters:**
- Base64 requires output length to be a multiple of 4 characters
- JWT omits trailing `=` characters for compactness
- We restore padding before decoding to comply with Base64 standards

### Token Validation (`decode` method)

```python
@staticmethod
def decode(token: str) -> Tuple[Dict[str, Any], Dict[str, Any], str]:
    parts = token.strip().split(".")
    if len(parts) != 3:
        raise ValueError("Invalid JWT format...")
    
    header, payload, signature = parts
    # Decode and parse...
```

**Validation steps:**
1. Strip whitespace from input
2. Split by `.` delimiter
3. Verify exactly 3 parts exist
4. Decode each part (header and payload only)
5. Raise `ValueError` if any step fails

### Expiration Analysis (`get_expiration_info` method)

This method extracts and calculates expiration-related information:

```python
@staticmethod
def get_expiration_info(payload: Dict[str, Any]) -> Dict[str, Any]:
    if "exp" not in payload:
        return {
            "status": "No expiration set",
            ...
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
```

**Key implementation details:**

1. **UTC Timezone**: Uses `timezone.utc` to ensure consistent time comparison
2. **ISO8601 Formatting**: Converts timestamps to ISO8601 strings for readability
3. **Timedelta Calculation**: Computes remaining time as a Python `timedelta` object
4. **Null Handling**: Returns null for `time_remaining` if already expired
5. **Status Determination**: Compares current time against expiration time

**Why UNIX timestamps?**
- JWT standard uses UNIX timestamps (seconds since epoch)
- Universal format, timezone-independent
- Easy to compare and calculate time differences

### Standard Claims Extraction (`get_standard_claims` method)

```python
@staticmethod
def get_standard_claims(payload: Dict[str, Any]) -> Dict[str, Any]:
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
```

**Features:**
- Only includes standard claims that exist in the payload
- Converts timestamp claims (iat, exp, nbf) to both machine-readable and human-readable formats
- Preserves string-type claims (iss, sub, aud, jti) as-is

### Output Formatting (`format_output` method)

The `format_output` method creates a structured, readable display:

```
============================================================
JWT DECODER
============================================================

Token Status: VALID
Expires: 2026-07-23T17:08:43+00:00
Time Remaining: 0:59:41.565442

------------------------------------------------------------
HEADER
------------------------------------------------------------
{...}

------------------------------------------------------------
STANDARD CLAIMS
------------------------------------------------------------
{...}

------------------------------------------------------------
ALL CLAIMS
------------------------------------------------------------
{...}

------------------------------------------------------------
SIGNATURE
------------------------------------------------------------
signature_preview...

============================================================
```

**Design decisions:**
- **ASCII borders**: Use `=` and `-` for clear section separation
- **Hierarchical organization**: Status at top, followed by header, claims, signature
- **Conditional sections**: Standard claims only shown if present, controlled by `show_all_claims` flag
- **Signature preview**: Only show first 50 characters for readability
- **JSON pretty-printing**: `indent=2` for human-readable nested structures

## Command-Line Interface

### Argument Parsing

The script uses Python's `argparse` module for flexible CLI:

```python
parser = argparse.ArgumentParser(
    description="Decode and inspect JSON Web Tokens",
    formatter_class=argparse.RawDescriptionHelpFormatter,
    epilog="""Examples:..."""
)

parser.add_argument("token", nargs="?", default=None, help="JWT token to decode")
parser.add_argument("-e", "--env", default="JWT_TOKEN", help="...")
parser.add_argument("-f", "--file", help="...")
parser.add_argument("--no-all-claims", action="store_true", help="...")
```

**Key features:**
- **Optional positional argument**: `token` can be provided or omitted
- **Environment variable fallback**: `-e` flag allows custom env var names
- **File input**: `-f` flag reads token from a file
- **Output control**: `--no-all-claims` flag hides non-standard claims

### Input Priority

The script resolves token input in this order:

1. **Command-line argument**: Highest priority
   ```bash
   ./jwt_decoder.py <token>
   ```

2. **File input** (via `-f` flag): Second priority
   ```bash
   ./jwt_decoder.py -f token.txt
   ```

3. **Environment variable**: Lowest priority (default: `JWT_TOKEN`)
   ```bash
   export JWT_TOKEN=<token>
   ./jwt_decoder.py
   ```

This design allows flexible usage patterns while maintaining predictability.

## Error Handling

### Error Conditions

The script handles several error scenarios:

1. **Invalid JWT Format**
   ```
   Error: Invalid JWT format. Token must contain 3 parts separated by dots.
   ```
   - Triggered when token doesn't have exactly 3 dot-separated parts

2. **Base64 Decoding Failure**
   ```
   Error: Failed to decode token: <specific error>
   ```
   - Triggered when Base64URL decoding fails
   - Could indicate corrupted or malformed token

3. **JSON Parsing Failure**
   - Implicitly caught by `Failed to decode token` error
   - Indicates invalid JSON in header or payload

4. **File Not Found**
   ```
   Error: File not found: <filepath>
   ```
   - Triggered when `-f` flag points to non-existent file

5. **No Token Provided**
   ```
   Error: No JWT token provided.
   Provide a token as a command-line argument, via JWT_TOKEN environment variable, or with --file.
   ```
   - Triggered when no token found from any input source

### Error Recovery

All errors:
- Write to `stderr` (not stdout)
- Include helpful context messages
- Exit with status code 1 (indicating failure)
- Some errors trigger help text display

## Data Flow Diagram

```
User Input
    ├─ Command Line Argument
    ├─ Environment Variable
    └─ File Path
        │
        ↓
    validate_input()
        │
        ↓
    Read Token
        │
        ↓
    JWTDecoder.decode(token)
        │
        ├─ Split by "."
        ├─ Base64URL decode header
        ├─ Base64URL decode payload
        └─ Extract signature (unchanged)
        │
        ↓
    Process Components
        ├─ JWTDecoder.get_expiration_info()
        ├─ JWTDecoder.get_standard_claims()
        └─ Prepare signature preview
        │
        ↓
    JWTDecoder.format_output()
        │
        ↓
    Print to stdout
```

## Security Considerations

### What This Tool Does NOT Do

1. **Does not verify signatures**: The signature is displayed but never validated against the key material
2. **Does not validate claims**: Does not check if a token is actually valid for your application
3. **Does not encrypt/decrypt**: Only Base64-decodes (not encrypted) parts
4. **Does not make network calls**: All processing is local

### Security Best Practices

- **Local processing only**: No data is transmitted to external services
- **Read-only operation**: The script only reads and displays tokens, never modifies them
- **Input validation**: Validates token structure before attempting to decode
- **Error isolation**: Errors are caught and reported without exposing internal state

### When Using Tokens

- **Never log tokens**: Don't copy tokens to version control or logs
- **Keep tokens secure**: Treat as sensitive credentials
- **Use HTTPS**: When transmitting tokens over networks
- **Verify signatures**: In production, always verify token signatures with your public key
- **Check expiration**: Always validate the `exp` claim matches your expectations

## Performance Characteristics

- **Time Complexity**: O(n) where n is the token length (for decoding)
- **Space Complexity**: O(n) for storing decoded JSON structures
- **Typical execution**: < 10ms for standard tokens
- **Bottleneck**: JSON parsing (negligible for typical payload sizes)

## Dependencies Analysis

The script uses only Python standard library:

| Module | Purpose | Availability |
|--------|---------|--------------|
| `sys` | Exit codes, stderr output | Python 3.0+ |
| `json` | JSON parsing | Python 2.6+ |
| `base64` | Base64URL decoding | Python 2.4+ |
| `argparse` | CLI argument parsing | Python 2.7+ |
| `datetime` | Timestamp handling | Python 2.3+ |
| `typing` | Type hints | Python 3.5+ |
| `os` | Environment variable access | Python 2.0+ |

**Minimum Python Version**: 3.6+ (due to type hints and f-strings could be 3.5+, but 3.6+ is reasonable)

## Future Enhancement Possibilities

1. **Signature Verification**: Add optional RSA/HMAC signature verification
2. **Custom Claim Formatting**: Allow plugins for domain-specific claim display
3. **Token Comparison**: Compare two tokens to highlight differences
4. **Batch Processing**: Decode multiple tokens from a file or stdin
5. **Output Formats**: JSON output mode, YAML, XML
6. **Claim Validation**: Validate claims against specified rules
7. **Performance Optimization**: Cache decoding for repeated tokens
8. **Token Generation**: Generate tokens with specified claims

## Testing Considerations

Key test cases to consider:

1. **Valid tokens**: Various token formats with different claims
2. **Edge cases**:
   - Tokens without expiration
   - Expired tokens
   - Tokens with custom claims only
   - Minimal tokens (only required fields)
3. **Error cases**:
   - Malformed tokens (missing parts, invalid Base64)
   - Invalid JSON in header/payload
   - Missing environment variable
   - Non-existent file
4. **Input methods**:
   - Command-line argument
   - Environment variable
   - File input
   - Piped input

## Summary

The JWT Decoder Script is a lightweight, dependency-free utility that efficiently decodes and displays JWT tokens. Its design emphasizes:

- **Simplicity**: Uses only standard library, single-class architecture
- **Flexibility**: Multiple input methods and output options
- **Usability**: Clear error messages and formatted output
- **Security**: Local processing, no external calls
- **Robustness**: Comprehensive error handling and validation
