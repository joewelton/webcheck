# webcheck

A small Python tool for checking whether a link or email address looks authentic before you trust it. Enter a URL, bare domain or email address and it tells you whether the site is reachable, whether the address contains unusual characters, and whether the site's TLS (HTTPS) certificate is valid and who issued it.

> **Portfolio project.** This was built as a personal portfolio piece and made partially with [Claude](https://claude.ai), Anthropic's AI assistant.

## Why it helps spot suspicious links

- **Lookalike characters:** phishing links often swap in characters that look like normal letters, such as a Cyrillic `а` instead of a Latin `a`. The character check flags anything outside normal URL/email characters.
- **Uppercase view:** shows the address in capitals, which makes swaps like `l` vs `I` or `rn` vs `m` easier to see.
- **Certificate details:** a real site's certificate should be valid, issued to the domain you expect, and signed by a known authority. An expired, mismatched or self-signed certificate is a warning sign.
- **Reachability:** confirms the site responds and shows the HTTP status code.

No single check proves a link is safe, but together they make suspicious ones easier to catch.

## Files and functions

All files are in the [`webcheck/`](webcheck/) folder.

| File | Function | What it does |
|------|----------|--------------|
| `webcheck.py` | `checkwebsite(url)` | Sends a request to the site and reports whether it's reachable, or the status code or error it returns. Bare domains and emails get `https://` added. |
| | `certificatecheck(url)` | Prints the certificate's owner, issuer, serial number, validity dates, days until expiry (warns under 30), TLS version and the domains it covers. |
| | `uppercase(url)` | Returns the address in uppercase for manual inspection. |
| | `breakdown(url)` | Lists any character that isn't a normal URL/email character, with its position. |
| | `main()` | Asks for an address in the terminal and runs every check. |
| `check_cert.py` | `check_certificate(url_or_host)` | Connects with a TLS handshake only (no page is downloaded), verifies the certificate against your system's trusted authorities and returns its details. Standard library only. |
| `gui.py` | | A simple tkinter window for running all the checks without the terminal. |

## Usage

Requires Python 3 and the `requests` package:

```
pip install requests
```

From the `webcheck` folder, open the window:

```
python gui.py
```

Or run it in the terminal:

```
python webcheck.py
```

Type an address such as `https://www.python.org`, `github.com` or `someone@example.com` and press **Check** (or Enter).

To check just a certificate from the command line:

```
python check_cert.py github.com expired.badssl.com
```
