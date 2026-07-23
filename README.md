# JWT Decoder Script

A command-line Python script to decode and inspect JSON Web Tokens (JWTs).

## Features

- **Decode JWTs** - Parse JWT headers, payloads, and signatures
- **Token Status** - Display whether tokens are valid or expired
- **Expiration Info** - Show expiration dates and time remaining
- **Standard Claims** - Display common JWT claims (iss, sub, aud, iat, exp, nbf, jti)
- **All Claims** - View all claims in the token payload
- **Multiple Input Methods** - Accept token from command line, environment variable, or file

## Installation

No external dependencies required! The script uses only Python standard library.

Make the script executable:

```bash
chmod +x jwt_decoder.py
```

Optionally, create a symlink or alias for easier access:

```bash
# Add to ~/.zshrc or ~/.bashrc
alias jwt-decode="/path/to/jwt_decoder.py"
```

## Usage

### From Command Line

```bash
./jwt_decoder.py eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### From Environment Variable

```bash
export JWT_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
./jwt_decoder.py
```

Or with a custom environment variable:

```bash
export MY_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
./jwt_decoder.py --env MY_TOKEN
```

### From File

```bash
./jwt_decoder.py --file token.txt
```

### Options

```
positional arguments:
  token            JWT token to decode

options:
  -h, --help       Show help message and exit
  -e, --env ENV    Environment variable to read token from (default: JWT_TOKEN)
  -f, --file FILE  Read token from file
  --no-all-claims  Hide all claims and only show standard claims
```

## Examples

**Decode a token from command line:**
```bash
./jwt_decoder.py eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c
```

**Decode a token from environment variable:**
```bash
JWT_TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9... ./jwt_decoder.py
```

**Decode a token from a file (only standard claims):**
```bash
./jwt_decoder.py --file /path/to/token.txt --no-all-claims
```

## Sample Output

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
{
  "alg": "HS256",
  "typ": "JWT"
}

------------------------------------------------------------
STANDARD CLAIMS
------------------------------------------------------------
{
  "sub": "user123",
  "iat": {
    "timestamp": 1784822923,
    "date": "2026-07-23T16:08:43+00:00"
  },
  "exp": {
    "timestamp": 1784826523,
    "date": "2026-07-23T17:08:43+00:00"
  }
}

------------------------------------------------------------
ALL CLAIMS
------------------------------------------------------------
{
  "sub": "user123",
  "name": "Alice Smith",
  "iat": 1784822923,
  "exp": 1784826523
}

------------------------------------------------------------
SIGNATURE
------------------------------------------------------------
test_signature_12345

============================================================
```

## Security

This tool performs all decoding in your shell. No data is sent to any external server. Your tokens are never stored or logged.

## How It Works

1. Accepts a JWT token via command line, environment variable, or file
2. Splits the token into three parts (header, payload, signature)
3. Base64url-decodes each part (except signature)
4. Parses the decoded JSON
5. Displays the information with expiration status and human-readable timestamps

## JWT Format

A JWT consists of three parts separated by dots:

```
[header].[payload].[signature]
```

- **Header**: Contains metadata about the token (algorithm, type)
- **Payload**: Contains the claims (data)
- **Signature**: Used to verify the token's authenticity (not verified by this tool)

## Requirements

- Python 3.6+
- No external packages required (uses only Python standard library)
