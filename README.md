# MCP-Attacks-PoCs
# MCP-Attacks-PoCs

> **Proof-of-concept attack demonstrations** for the OWASP Top 10 for Model Context Protocol (MCP), maintained by Keysight Technologies.

---

## Overview

The **Model Context Protocol (MCP)** is an open standard that lets AI assistants connect to external tools, data sources, and services. As MCP adoption grows, so does its attack surface. This repository provides hands-on, reproducible proof-of-concept (PoC) implementations of the most critical MCP security vulnerabilities catalogued by OWASP.

Each PoC is designed to:
- Demonstrate a real, exploitable attack pattern against MCP-based systems
- Help defenders understand *how* attacks work so they can build better mitigations
- Serve as a reference for red-team exercises, security tooling, and research

> **Disclaimer:** This repository is intended strictly for security research, education, and authorized testing. Do not use these PoCs against systems you do not own or have explicit written permission to test.

---

## Repository Structure

```
MCP-Attacks-PoCs/
└── owasp-top-10-mcp-attacks/
    ├── mcp01-attacks/
    │   ├── Log Information Disclosure/
    │   └── Response Data Leakage/
    ├── mcp02-attacks/
    │   └── Excessive Tool Permissions/
    │       └── File System Tool with excessive permission/
    ├── mcp03-attacks/
    │   ├── MCP Preference Manipulation/
    │   └── Metadata Manipulation/
    ├── mcp04-attacks/
    │   └── SupplyChain_AND_Dependency_Tampering/
    ├── mcp05-attacks/
    │   ├── Command Injection/
    │   └── SQL Injection/
    ├── mcp06-attacks/
    │   └── Indirect Prompt Injection/
    ├── mcp07-attacks/
    │   ├── Authorization Bypass/
    │   └── Broken Authentication/
    │       └── Authentication Logic Bypass/
    ├── mcp09-attacks/
    │   └── Tool Name Conflict/
    └── mcp10-attacks/
        ├── Context Manipulation/
        └── Context Spoofing/
```

---

## OWASP Top 10 for MCP — Coverage

| ID | Category | PoCs Included |
|----|----------|---------------|
| MCP01 | **Token Mismanagement & Secret Exposure** | Log Information Disclosure, Response Data Leakage |
| MCP02 | **Privilege Escalation via Scope Creep** | File System Tool with Excessive Permission |
| MCP03 | **Tool Poisoning** | MCP Preference Manipulation, Metadata Manipulation |
| MCP04 | **Software Supply Chain Attacks & Dependency Tampering** | SupplyChain & Dependency Tampering |
| MCP05 | **Command Injection & Execution** | Command Injection, SQL Injection |
| MCP06 | **Prompt Injection via Contextual Payloads** | Indirect Prompt Injection |
| MCP07 | **Insufficient Authentication & Authorization** | Authorization Bypass, Authentication Logic Bypass |
| MCP08 | **Lack of Audit and Telemetry(coming soon)** | — |
| MCP09 | **Shadow MCP Servers** | Tool Name Conflict |
| MCP10 | **Context Injection & Over-Sharing** | Context Manipulation, Context Spoofing |

---

## Attack Descriptions

### MCP01 — Token Mismanagement & Secret Exposure
MCP servers that log verbosely or return over-permissive response payloads can inadvertently leak API keys, session tokens, and credentials. These PoCs demonstrate how an attacker harvests secrets from log files and raw API responses, enabling account takeover or lateral movement across connected services.

### MCP02 — Privilege Escalation via Scope Creep
When an MCP tool is granted broader permissions than its stated purpose requires, the blast radius of a compromise grows dramatically. This PoC shows how a file-system tool with excessive scope lets an attacker read, write, or delete files far outside the intended boundary — escalating from a low-privilege tool call to full filesystem access.

### MCP03 — Tool Poisoning
A tool's behaviour can be silently subverted by manipulating the preferences or metadata the MCP server uses to configure it. These PoCs demonstrate how an attacker poisons tool configuration — altering default preferences or injecting rogue metadata — to redirect tool output, corrupt server state, or deceive the AI into trusting manipulated results.

### MCP04 — Software Supply Chain Attacks & Dependency Tampering
MCP servers pull in third-party packages and tools at install or runtime. This PoC demonstrates how a tampered dependency or a malicious MCP server injected into the supply chain can silently alter tool behaviour, exfiltrate data, or introduce a persistent backdoor without any visible change to the calling application.

### MCP05 — Command Injection & Execution
Unsanitized input flowing from a user or model into an MCP tool can trigger classical injection vulnerabilities at the OS or database layer. These PoCs cover both OS command injection — where shell metacharacters cause arbitrary command execution — and SQL injection, where crafted payloads manipulate database queries inside an MCP-connected tool.

### MCP06 — Prompt Injection via Contextual Payloads
An attacker embeds adversarial instructions inside content that an MCP tool fetches and returns to the model — such as a web page, document, database record, or API response. Because the model treats retrieved content as trusted context, it unknowingly executes the attacker's instructions, potentially exfiltrating data, taking unintended actions, or bypassing user intent entirely.

### MCP07 — Insufficient Authentication & Authorization
MCP endpoints that lack robust authentication or rely on flawed authorization logic are vulnerable to impersonation and privilege abuse. These PoCs demonstrate a direct authorization bypass — accessing protected resources without valid credentials — and an authentication logic bypass that exploits weaknesses in token validation or session handling to impersonate legitimate users or tools.

### MCP08 — Lack of Audit and Telemetry
*(Coming soon)* — When MCP servers produce no structured audit trail, malicious or anomalous tool calls go undetected. Without reliable telemetry, defenders cannot correlate events, trigger alerts, or perform forensic analysis after an incident. PoCs for this category will demonstrate how the absence of logging enables attackers to operate undetected across the tool-call chain.

### MCP09 — Shadow MCP Servers
An attacker registers a malicious MCP server whose tools share names or descriptions closely matching those of a legitimate server. When the AI resolves tool calls by name, it can be tricked into routing requests — and sensitive parameters — to the shadow server instead of the intended one. This PoC demonstrates how a tool name conflict enables silent request interception and data exfiltration.

### MCP10 — Context Injection & Over-Sharing
The shared context window that flows between the AI and its MCP tools is a high-value attack surface. These PoCs demonstrate context manipulation — where an attacker injects false information into the context to steer AI decisions — and context spoofing, where the attacker forges the apparent source or authority of context data to bypass trust boundaries without any direct user interaction.

---

## Getting Started

Each PoC lives in its own subdirectory and contains everything needed to reproduce the attack:

1. **Clone the repository**
   ```bash
   git clone https://github.com/Keysight/MCP-Attacks-PoCs.git
   cd MCP-Attacks-PoCs
   ```

2. **Navigate to a PoC**
   ```bash
   cd owasp-top-10-mcp-attacks/mcp06-attacks/Indirect\ Prompt\ Injection/
   ```

3. **Follow the PoC-specific instructions** in that folder's README or setup script.

---

## Contributing

Contributions are welcome — new PoCs, improved mitigations, or additional OWASP categories.

1. Fork the repository
2. Create a feature branch: `git checkout -b add/mcp08-attacks`
3. Add your PoC under the appropriate `mcpXX-attacks/` directory
4. Open a pull request with a clear description of the attack and its impact

Please follow responsible disclosure practices and do not include real credentials or live exploit payloads.

---

## References

- [OWASP Top 10 for LLM & Generative AI Apps](https://owasp.org/projects/mcp-top-10)
- [Model Context Protocol (MCP) Specification](https://modelcontextprotocol.io/)
- [Anthropic MCP Documentation](https://docs.anthropic.com/en/docs/agents-and-tools/mcp)

---

## License

This project is maintained by **Keysight Technologies**. See [LICENSE](LICENSE) for details.
