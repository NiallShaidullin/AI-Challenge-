# prompts.md (Template)

Document each LLM interaction: prompt, constraint, expected output format, and 1–2 lines of rationale.

1. UKNOWN device_type in source_row = 2.
Prompt: I need to resolve an ambiguous case. Here is the metadata needed to be considered: source_row: 2 ip address: 10.0.1.300 hostname: host-02 mac: 11:22:33:44:55:66 owner: ops owner email: "" owner team: "" reverse_ptr: "" subnet_cidr: "" ip_valid: FALSE device_type: UKNOWN device_type needs to be resolved. Keep the temperature at 0.2. Provide a rationale. provide an output in JSON format.
Output:
{
  "source_row": 2,
  "ip_address": "10.0.1.300",
  "hostname": "host-02",
  "mac": "11:22:33:44:55:66",
  "owner": "ops",
  "owner_email": "",
  "owner_team": "",
  "reverse_ptr": "",
  "subnet_cidr": "",
  "ip_valid": false,
  "device_type": "unknown",
  "device_type_confidence": 0.15,
  "rationale": "Classification signals are unreliable: the IP is invalid (octet 300 > 255), PTR and subnet are empty, and the MAC’s first octet (0x11) is odd, indicating a multicast address rather than a normal unicast NIC—suggesting placeholder or corrupted data. While the owner string 'ops' could imply infrastructure, the contradictory/invalid network fields prevent a justified inference of server or network appliance. Therefore device type remains unknown with low confidence."
}
Decision: I will set that field to "Invalid" with confidence level set to 1.0 due to IP address's last octet being > 255

2. UKNOWN device_type in source_row = 3.
Prompt: I need to resolve an ambiguous case. Here is the metadata needed to be considered: source_row: 3 ip address: 10.0.1 hostname: host03 mac: aa:bb:cc:dd:ee:ff owner: Jane owner email: "" owner team: "" reverse_ptr: "" subnet_cidr: "" ip_valid: FALSE device_type: UKNOWN device_type needs to be resolved. Keep the temperature at 0.2. Provide a rationale. provide an output in JSON format.
Output: 
{
  "source_row": 3,
  "ip_address": "10.0.1",
  "hostname": "host03",
  "mac": "aa:bb:cc:dd:ee:ff",
  "owner": "Jane",
  "owner_email": "",
  "owner_team": "",
  "reverse_ptr": "",
  "subnet_cidr": "",
  "ip_valid": false,
  "device_type": "workstation",
  "device_type_confidence": 0.45,
  "rationale": "Personal owner name ('Jane') suggests a user-assigned endpoint; hostname 'host03' fits generic client naming; MAC is unicast and locally administered (privacy/randomized), common for laptops/phones. However, the IP is invalid (not four octets) and DNS/subnet metadata are empty, so classification remains tentative."
}
Decision: I will keep the entry set to "uknown" due to confidence level threshold set to 0.6.
3. UKNOWN device_type in source_row = 9.
Prompt: I need to resolve an ambiguous case. Here is the metadata needed to be considered: source_row: 9 ip address: abc.def.ghi.jkl hostname: badhost mac: "" owner: "" owner email: "" owner team: "" reverse_ptr: "" subnet_cidr: "" ip_valid: FALSE device_type: UKNOWN device_type needs to be resolved. Keep the temperature at 0.2. Provide a rationale. provide an output in JSON format.
Output:
{
  "source_row": 9,
  "ip_address": "abc.def.ghi.jkl",
  "hostname": "badhost",
  "mac": "",
  "owner": "",
  "owner_email": "",
  "owner_team": "",
  "reverse_ptr": "",
  "subnet_cidr": "",
  "ip_valid": false,
  "device_type": "unknown",
  "device_type_confidence": 0.05,
  "rationale": "The IP address is a non-numeric string and not a valid IPv4 format, indicating either corrupted data, placeholder text, or test input. There is no MAC address, ownership information, DNS data, or network context to infer a device role. With no reliable classification signals, the device type must remain unknown."
}
Decision: I will set the field to "Invalid" due to invalid ip address field and the lack of mac address and host name.
   4. UKNOWN device_type in source_row = 13.
   Prompt: I need to resolve an ambiguous case. Here is the metadata needed to be considered: source_row: 13 ip address: 8.8.8.8 hostname: dns-google site: DC1 mac: "" owner: "" owner email: "" owner team: "" reverse_ptr: 8.8.8.8.in-addr.arpa subnet_cidr: "" ip_valid: TRUE device_type: UKNOWN device_type needs to be resolved. Keep the temperature at 0.2. Provide a rationale. provide an output in JSON format.
   Output: 
   {
     "source_row": 13,
     "ip_address": "8.8.8.8",
     "hostname": "dns-google",
     "site": "DC1",
     "mac": "",
     "owner": "",
     "owner_email": "",
     "owner_team": "",
     "reverse_ptr": "8.8.8.8.in-addr.arpa",
     "subnet_cidr": "",
     "ip_valid": true,
     "device_type": "dns_resolver",
     "device_type_confidence": 0.95,
     "rationale": "8.8.8.8 is the well-known Google Public DNS anycast address. The hostname 'dns-google' aligns with this role. Lack of internal ownership/MAC and the public IP indicate an external resolver, not an inventory-managed endpoint."
   }
Decision: I will set the field to "dns_resolver" because this ip address is DNS anycast address.
5. UKNOWN device_type in source_row = 13.
Prompt: I need to resolve an ambiguous case. Here is the metadata needed to be considered: source_row: 15 ip address: "" hostname: missing-ip  mac: "" owner: "" owner email: "" owner team: "" reverse_ptr: ""  subnet_cidr: "" ip_valid: FALSE device_type: UKNOWN device_type needs to be resolved. Keep the temperature at 0.2. Provide a rationale. provide an output in JSON format.
Output:
{
  "source_row": 15,
  "ip_address": "",
  "hostname": "missing-ip",
  "mac": "",
  "owner": "",
  "owner_email": "",
  "owner_team": "",
  "reverse_ptr": "",
  "subnet_cidr": "",
  "ip_valid": false,
  "device_type": "unknown",
  "device_type_confidence": 0.05,
  "rationale": "No IP address is present, making it impossible to associate the record with a network endpoint. There is no MAC address, ownership, or DNS metadata that could provide classification indicators. With no identifying network attributes, the device type cannot be determined."
}
Decision: I will set the field to "invalid" due to absence of the ip address.


