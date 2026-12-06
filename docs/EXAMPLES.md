# Worked Examples

Each example shows the input ticket, the assistant classification, the ranked similar historical tickets with source evidence, and the final recommended resolution. Data is synthetic.

## Example 1: VPN failure from home

**Input**

- Title: VPN not working from home
- Description: Cannot connect to the company VPN after logging in today.
- Symptoms: VPN authentication error, tunnel does not come up
- Application / Service / Environment: VPN / VPN Gateway / Remote

**Classification**

- Category: Network (subcategory VPN)
- Priority: High · Intent: Connection Issue
- Confidence: 36.21%

**Similar historical tickets (evidence)**

| Rank | Ticket | Title | Similarity | Matched fields |
|---|---|---|---|---|
| 1 | T010 | VPN cannot connect from home | 87.89% | title, description, symptoms, affected_service |
| 2 | T007 | VPN connection error | 81.7% | title, description, symptoms, affected_service |
| 3 | T001 | WiFi not working | 42.01% | description, symptoms |

- **T010 — VPN cannot connect from home**: Working from home and the VPN keeps failing to establish a tunnel.  
  Resolution: —  
  Why it supports the result: Matches on title, description, symptoms, affected_service with similar symptoms/service.
- **T007 — VPN connection error**: Unable to connect to the company VPN from a remote location.  
  Resolution: Verify VPN configuration and reinstall the VPN client profile.  
  Why it supports the result: Matches on title, description, symptoms, affected_service with similar symptoms/service.
- **T001 — WiFi not working**: Unable to connect to office WiFi on the corporate laptop.  
  Resolution: Restart router and check network configuration; rejoin the corporate SSID.  
  Why it supports the result: Matches on description, symptoms with similar symptoms/service.

**Recommended resolution**

> Based on historical ticket T007, to resolve the VPN connection error and authentication issue when working from home, please verify your VPN configuration and reinstall the VPN client profile.

- Recommendation confidence: 95.0%
- Answer source: llm
- Low confidence: False · Needs escalation: False
- Evidence ticket ids: T010, T007, T001

---

## Example 2: Outlook login failure

**Input**

- Title: Outlook login failure
- Description: Outlook keeps rejecting the password for my account.
- Symptoms: Repeated credential prompts, mobile mail still syncing
- Application / Service / Environment: Outlook / Email Service / Office

**Classification**

- Category: Application (subcategory Email)
- Priority: High · Intent: Connection Issue
- Confidence: 36.34%

**Similar historical tickets (evidence)**

| Rank | Ticket | Title | Similarity | Matched fields |
|---|---|---|---|---|
| 1 | T002 | Outlook login failure | 93.33% | title, description, symptoms, affected_service |
| 2 | T004 | Password reset | 57.88% | title, description, symptoms, affected_service |
| 3 | T006 | Outlook crashing | 54.83% | title, description, affected_service |

- **T002 — Outlook login failure**: Unable to log in to Outlook, password rejected repeatedly.  
  Resolution: Reset Outlook credentials and clear the cached credential manager entry.  
  Why it supports the result: Matches on title, description, symptoms, affected_service with similar symptoms/service.
- **T004 — Password reset**: Unable to access account after forgetting the password.  
  Resolution: Use the approved password reset process and verify identity factors.  
  Why it supports the result: Matches on title, description, symptoms, affected_service with similar symptoms/service.
- **T006 — Outlook crashing**: Outlook application closes unexpectedly while opening mail.  
  Resolution: Repair Outlook installation and rebuild the local profile.  
  Why it supports the result: Matches on title, description, affected_service with similar symptoms/service.

**Recommended resolution**

> To resolve the Outlook login failure and repeated password rejection, please reset your Outlook credentials and clear the cached credential manager entry, as noted in ticket T002.

- Recommendation confidence: 95.0%
- Answer source: llm
- Low confidence: False · Needs escalation: False
- Evidence ticket ids: T002, T004, T006

---

## Example 3: Printer not responding

**Input**

- Title: Printer not responding
- Description: The office floor printer is not printing queued documents.
- Symptoms: Jobs stuck in the queue, printer shows offline
- Application / Service / Environment: Print Service / Print Service / Office

**Classification**

- Category: Hardware (subcategory Printer)
- Priority: Medium · Intent: Device Issue
- Confidence: 33.86%

**Similar historical tickets (evidence)**

| Rank | Ticket | Title | Similarity | Matched fields |
|---|---|---|---|---|
| 1 | T003 | Printer not responding | 96.82% | title, description, symptoms, affected_service |
| 2 | T005 | Internet slow | 40.86% | description, affected_service |
| 3 | T001 | WiFi not working | 29.04% | description, affected_service |

- **T003 — Printer not responding**: Office floor printer does not print queued documents.  
  Resolution: Check printer connection, power-cycle it and clear the print spooler.  
  Why it supports the result: Matches on title, description, symptoms, affected_service with similar symptoms/service.
- **T005 — Internet slow**: Office internet connection is very slow across the floor.  
  Resolution: Check network bandwidth, identify saturation and apply QoS rules.  
  Why it supports the result: Matches on description, affected_service with similar symptoms/service.
- **T001 — WiFi not working**: Unable to connect to office WiFi on the corporate laptop.  
  Resolution: Restart router and check network configuration; rejoin the corporate SSID.  
  Why it supports the result: Matches on description, affected_service with similar symptoms/service.

**Recommended resolution**

> To resolve the printer not responding issue where jobs are stuck in the queue and the printer shows offline, please check the printer connection, power-cycle the printer, and clear the print spooler (Reference: T003).

- Recommendation confidence: 96.82%
- Answer source: llm
- Low confidence: False · Needs escalation: False
- Evidence ticket ids: T003, T005, T001

---

## Example 4: Ambiguous low-evidence request

**Input**

- Title: My screen flickers sometimes
- Description: The laptop screen flickers occasionally, not sure why.
- Symptoms: Intermittent flicker, no error message
- Application / Service / Environment: — / — / Office

**Classification**

- Category: Network (subcategory Connectivity)
- Priority: High · Intent: Connection Issue
- Confidence: 36.72%

**Similar historical tickets (evidence)**

| Rank | Ticket | Title | Similarity | Matched fields |
|---|---|---|---|---|
| 1 | T005 | Internet slow | 31.11% | — |
| 2 | T008 | Keyboard not working | 27.51% | description |
| 3 | T001 | WiFi not working | 26.72% | description |

- **T005 — Internet slow**: Office internet connection is very slow across the floor.  
  Resolution: Check network bandwidth, identify saturation and apply QoS rules.  
  Why it supports the result: Semantically similar ticket based on embedding similarity.
- **T008 — Keyboard not working**: External keyboard is not responding after docking the laptop.  
  Resolution: Check the USB connection and try a different port or replacement keyboard.  
  Why it supports the result: Matches on description with similar symptoms/service.
- **T001 — WiFi not working**: Unable to connect to office WiFi on the corporate laptop.  
  Resolution: Restart router and check network configuration; rejoin the corporate SSID.  
  Why it supports the result: Matches on description with similar symptoms/service.

**Recommended resolution**

> The historical ticket context does not contain any information regarding laptop screen flickering. Therefore, I cannot provide troubleshooting steps.

- Recommendation confidence: 0.0%
- Answer source: llm
- Low confidence: True · Needs escalation: True
- Evidence ticket ids: T005, T008, T001

---
