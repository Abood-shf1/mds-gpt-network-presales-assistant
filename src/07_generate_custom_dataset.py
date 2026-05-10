import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
CUSTOM_DIR = BASE_DIR / "data" / "custom"
OUTPUT_FILE = CUSTOM_DIR / "network_documentation_v2.jsonl"


def save_jsonl(records, output_path):
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")


def main():
    records = [
        {
            "instruction": "Generate a professional Low-Level Design section for VLAN segmentation.",
            "input": "Customer has three departments: Sales, Finance, and IT. VLAN 10 is for Sales, VLAN 20 is for Finance, and VLAN 30 is for IT. Inter-VLAN routing will be handled at the core switch.",
            "output": "The VLAN segmentation design will logically separate traffic between the Sales, Finance, and IT departments. VLAN 10 will be assigned to Sales users, VLAN 20 will be assigned to Finance users, and VLAN 30 will be assigned to IT users. Inter-VLAN routing will be performed at the core switch to allow controlled communication between departments. Access ports should be assigned to the appropriate VLAN based on user location, while uplink ports should be configured as trunk links to carry the required VLANs between switches. This design improves security, reduces broadcast traffic, and simplifies network management."
        },
        {
            "instruction": "Generate a professional High-Level Design paragraph for a three-tier campus network.",
            "input": "The network includes core, distribution, and access layers. The design should support redundancy, scalability, and centralized management.",
            "output": "The proposed campus network will follow a three-tier architecture consisting of core, distribution, and access layers. The core layer will provide high-speed backbone connectivity, the distribution layer will handle routing, policy enforcement, and aggregation, while the access layer will connect end-user devices. This architecture improves scalability, simplifies troubleshooting, supports redundancy, and provides a structured approach for future network expansion."
        },
        {
            "instruction": "Rewrite the following network note in a professional documentation style.",
            "input": "We will use OSPF between HQ and branches so routers learn routes automatically.",
            "output": "OSPF will be implemented between the headquarters and branch routers to enable dynamic route exchange. This design allows routers to automatically learn network routes, reduces dependency on static routing, and improves scalability as new branch networks are added. OSPF also provides faster convergence during link failures, supporting more reliable communication between sites."
        },
        {
            "instruction": "Suggest troubleshooting steps for a user who has an IP address but cannot reach the default gateway.",
            "input": "The user device has an IP address, but ping to the default gateway fails.",
            "output": "First, verify that the user device has the correct IP address, subnet mask, and default gateway. Next, check the physical connection, cable status, and switch port status. Confirm that the switch port is assigned to the correct VLAN and that the VLAN is active on the switch. Check the MAC address table to confirm that the user's MAC address is learned on the expected port. Then verify that the default gateway interface or SVI is up and configured with the correct IP address. If the issue continues, check for ACLs, port security, or firewall rules that may block traffic between the user device and the gateway."
        },
        {
            "instruction": "Generate troubleshooting steps for DHCP failure.",
            "input": "A user connects to the network but receives an APIPA address instead of a valid company IP address.",
            "output": "First, verify the physical connection and confirm that the switch port is up. Check that the port is assigned to the correct VLAN and that the VLAN has an active DHCP scope. If the DHCP server is located in another subnet, verify that DHCP relay or IP helper address is configured on the gateway interface. Check whether the DHCP scope has available addresses and confirm that there are no exclusions or reservations causing the issue. Finally, review switch, router, and DHCP server logs to identify request failures or blocked DHCP traffic."
        },
        {
            "instruction": "Generate a professional documentation section for OSPF routing design.",
            "input": "HQ has two routers connected to three branch routers. OSPF will be used as the dynamic routing protocol between HQ and branches.",
            "output": "OSPF will be used as the dynamic routing protocol between the headquarters and branch routers. The design will allow routers to automatically exchange routing information and select the best available path based on OSPF cost. The headquarters routers will provide central connectivity to the branch locations, while branch routers will advertise their local networks into OSPF. This approach improves scalability, simplifies route management, and supports faster convergence if a WAN link fails. OSPF area planning, router IDs, authentication, and route summarization should be defined during the detailed design stage."
        },
        {
            "instruction": "Explain OSPF in simple technical language for a network engineer.",
            "input": "",
            "output": "OSPF, or Open Shortest Path First, is a link-state dynamic routing protocol used inside an autonomous system. Each OSPF router shares link-state information with its neighbors and builds a topology database. The router then uses the Shortest Path First algorithm to calculate the best path to each destination network. OSPF supports areas, fast convergence, route summarization, authentication, and equal-cost load balancing. In IPv4 environments, OSPF uses multicast addresses 224.0.0.5 and 224.0.0.6 for OSPF communication."
        },
        {
            "instruction": "Generate a firewall policy documentation section.",
            "input": "Allow internal users to access the internet. Block unauthorized inbound traffic from the internet. Allow only required business applications between internal network segments.",
            "output": "The firewall policy will be designed to control traffic between internal users, internal systems, and external networks. Internal users will be allowed to access the internet based on approved security policies. Unauthorized inbound traffic from the internet will be denied by default to protect internal resources. Communication between internal network segments will be restricted to required business applications and approved ports only. Logging should be enabled for denied traffic and critical security rules to support monitoring, auditing, and troubleshooting."
        },
        {
            "instruction": "Generate a professional risk note for network migration.",
            "input": "Migration may cause downtime if routing and VLAN configuration are not verified before implementation.",
            "output": "A potential risk during the network migration is service downtime caused by incorrect routing or VLAN configuration. To reduce this risk, all routing tables, VLAN assignments, trunk links, and gateway interfaces should be validated before the migration window. A rollback plan should also be prepared to restore the previous configuration if unexpected issues occur during implementation."
        },
        {
            "instruction": "Rewrite the following technical note professionally.",
            "input": "The switch port is wrong VLAN so the user cannot reach network.",
            "output": "The user connectivity issue may be caused by an incorrect VLAN assignment on the access switch port. The switch port should be reviewed to confirm that it is assigned to the correct access VLAN. If the port is assigned to the wrong VLAN, the user device may receive incorrect network settings or fail to reach the required gateway and network resources."
        },
        {
            "instruction": "Generate a professional documentation section for DHCP design.",
            "input": "The company has multiple VLANs. DHCP server is centralized in the data center. Branch VLANs need to receive IP addresses from the central DHCP server.",
            "output": "The DHCP design will use a centralized DHCP server located in the data center to provide IP addressing services for multiple VLANs across the network. Each VLAN will have a dedicated DHCP scope that matches its subnet design. Since the DHCP server is not located in every VLAN, DHCP relay should be configured on the gateway interface or SVI for each VLAN. This allows DHCP requests from branch or user VLANs to be forwarded to the centralized DHCP server. The design simplifies IP address management and provides centralized control over DHCP scope configuration, reservations, and lease monitoring."
        },
        {
            "instruction": "Generate a professional Low-Level Design section for switch access port configuration.",
            "input": "Access switch ports will connect end-user devices. Each port should be assigned to the correct VLAN. Unused ports should be disabled.",
            "output": "Access switch ports will be configured based on the connected endpoint type and required VLAN assignment. User-facing ports should be configured as access ports and assigned to the appropriate department VLAN. Port descriptions should be added to improve operational visibility and troubleshooting. Unused ports should be administratively disabled to reduce the risk of unauthorized access. Where required, port security may be enabled to limit the number of allowed MAC addresses on each access port."
        },
        {
            "instruction": "Generate a professional documentation section for trunk link configuration.",
            "input": "Distribution switches connect to access switches. The links must carry VLAN 10, VLAN 20, and VLAN 30.",
            "output": "The links between the distribution and access switches will be configured as trunk links to carry multiple VLANs. VLAN 10, VLAN 20, and VLAN 30 should be allowed on the trunk links based on the required department connectivity. Trunk configuration should be consistent on both ends of each link to avoid VLAN mismatch issues. Native VLAN usage should be reviewed and aligned with the organization's security standards. This design allows multiple user VLANs to be transported between access and distribution layers using shared uplink connections."
        },
        {
            "instruction": "Suggest troubleshooting steps for VLAN mismatch on a trunk link.",
            "input": "Users in VLAN 20 cannot communicate through the uplink between access and distribution switches.",
            "output": "First, verify that VLAN 20 exists and is active on both the access and distribution switches. Next, check the trunk configuration on both ends of the uplink and confirm that VLAN 20 is allowed on the trunk. Review the native VLAN configuration to ensure there is no mismatch. Check spanning tree status to confirm that the VLAN is not blocked on the uplink. Finally, inspect interface counters and logs for errors, link flaps, or negotiation issues that may affect VLAN 20 traffic."
        },
        {
            "instruction": "Generate a professional documentation section for static routing.",
            "input": "A branch router needs a static default route pointing to the ISP next-hop address 192.0.2.1.",
            "output": "A static default route will be configured on the branch router to forward traffic destined for unknown external networks toward the ISP next-hop address 192.0.2.1. This route provides internet-bound connectivity for the branch site when no more specific route exists in the routing table. The default route should be validated using routing table verification and end-to-end connectivity testing. If redundancy is required, a backup default route or dynamic routing design should be considered."
        },
        {
            "instruction": "Explain the purpose of DHCP in enterprise networks.",
            "input": "",
            "output": "DHCP is used in enterprise networks to automatically assign IP addressing information to end-user devices. This information typically includes the IP address, subnet mask, default gateway, and DNS servers. DHCP reduces manual configuration effort, prevents many addressing errors, and simplifies network administration. In large environments, DHCP scopes should be planned carefully to match VLANs and subnets, and DHCP relay should be configured when the DHCP server is located in a different network segment."
        },
        {
            "instruction": "Explain the difference between access ports and trunk ports.",
            "input": "",
            "output": "An access port carries traffic for a single VLAN and is usually used to connect end-user devices such as PCs, printers, or IP phones. A trunk port carries traffic for multiple VLANs and is commonly used between switches, or between a switch and another network device that needs to transport several VLANs. Access ports send untagged traffic for the assigned VLAN, while trunk ports usually tag traffic using 802.1Q to identify the VLAN associated with each frame."
        },
        {
            "instruction": "Generate a professional note for wireless network segmentation.",
            "input": "Guest users should be separated from corporate users. Guest users should only access the internet.",
            "output": "The wireless network design should separate guest users from corporate users using dedicated SSIDs and VLANs. Guest wireless traffic should be mapped to a guest VLAN with internet-only access. Access from the guest VLAN to internal corporate resources should be denied by default. Corporate users should connect to a separate secured SSID with access controlled based on business requirements. This segmentation improves security and limits the risk of unauthorized access to internal systems."
        },
        {
            "instruction": "Generate a professional network implementation plan summary.",
            "input": "Implementation includes VLAN creation, trunk configuration, gateway configuration, DHCP relay, and connectivity testing.",
            "output": "The implementation plan will include creating the required VLANs, configuring trunk links between switches, assigning gateway interfaces for each VLAN, and enabling DHCP relay where centralized DHCP services are used. After configuration, the implementation team should perform connectivity testing within each VLAN, inter-VLAN routing validation, DHCP address assignment testing, and end-to-end access testing to required services. All changes should be documented and verified against the approved design before handover."
        },
        {
            "instruction": "Generate a professional rollback plan for a network change.",
            "input": "A VLAN and routing change will be implemented during a maintenance window.",
            "output": "The rollback plan should ensure that the network can be restored to its previous operational state if the VLAN or routing change causes unexpected service impact. Before implementation, the current device configurations should be backed up and verified. If rollback is required, the previous VLAN configuration, trunk settings, gateway interfaces, and routing configuration should be restored. After rollback, the team should validate user connectivity, routing reachability, and service availability before closing the maintenance window."
        },
        {
            "instruction": "Generate a professional acceptance testing section for a network implementation.",
            "input": "Testing must confirm VLAN connectivity, inter-VLAN routing, DHCP assignment, internet access, and firewall policy behavior.",
            "output": "Acceptance testing will validate that the implemented network design meets the approved requirements. The testing scope should include confirming user connectivity within each VLAN, verifying controlled inter-VLAN routing, validating DHCP address assignment, testing internet access, and confirming firewall policy behavior for allowed and denied traffic. Test results should be documented with evidence, including ping tests, routing table outputs, DHCP lease confirmation, and firewall log validation where applicable."
        },
        {
            "instruction": "Rewrite the following note professionally.",
            "input": "Firewall will block everything from outside except needed ports.",
            "output": "The firewall will deny unauthorized inbound traffic from external networks by default. Only approved ports and services required for business operations will be allowed based on documented security requirements. This approach reduces the attack surface and ensures that inbound access is restricted to authorized services only."
        },
        {
            "instruction": "Rewrite the following note professionally.",
            "input": "DHCP not working maybe helper missing.",
            "output": "The DHCP issue may be related to a missing or incorrect DHCP relay configuration. The gateway interface for the affected VLAN should be reviewed to confirm that the correct IP helper address is configured and pointing to the centralized DHCP server."
        },
        {
            "instruction": "Suggest troubleshooting steps for slow network performance.",
            "input": "Users report slow access to internal applications from one department VLAN.",
            "output": "First, confirm whether the issue affects all users in the VLAN or only specific endpoints. Check interface utilization, errors, drops, and duplex settings on the access and uplink ports. Verify that the VLAN is using the expected gateway and routing path to the internal application. Review firewall or access control policies that may introduce inspection delays. If the issue is application-specific, compare latency and packet loss between affected and unaffected VLANs to isolate whether the problem is network-related or application-related."
        },
        {
            "instruction": "Generate a professional documentation section for network monitoring.",
            "input": "The customer wants to monitor switches, routers, interface status, CPU, memory, and link utilization.",
            "output": "The network monitoring design should provide visibility into critical infrastructure devices, including switches and routers. Monitoring should include device availability, interface status, CPU utilization, memory utilization, link utilization, and error counters. Alerts should be configured for critical events such as device unreachable status, high interface utilization, link failure, and resource exhaustion. This approach helps the operations team detect issues early, reduce downtime, and support proactive network management."
        },
        {
            "instruction": "Generate a professional documentation section for network device backup.",
            "input": "The customer wants automatic backup of switch and router configurations.",
            "output": "Network device configuration backup should be implemented to protect switch and router configurations from accidental loss or misconfiguration. Automated backups should be scheduled regularly and stored in a secure location with appropriate access control. Backup versions should be retained based on the organization's operational policy. The backup process should also support quick restoration during incidents, failed changes, or device replacement scenarios."
        },
        {
            "instruction": "Generate a professional handover note after network implementation.",
            "input": "Implementation is completed. VLANs, trunks, gateways, and DHCP relay were configured. Testing was successful.",
            "output": "The network implementation has been completed successfully. The required VLANs, trunk links, gateway interfaces, and DHCP relay configuration were implemented according to the approved design. Post-implementation testing confirmed VLAN connectivity, inter-VLAN routing, DHCP address assignment, and access to required services. The final configuration should be backed up, and the implementation details should be handed over to the operations team for ongoing support."
        },
        {
            "instruction": "Generate a professional documentation section for network security segmentation.",
            "input": "Finance systems should only be accessible by Finance users and selected IT administrators.",
            "output": "Network security segmentation will be applied to restrict access to Finance systems. Finance users will be allowed to access the required Finance applications and services based on business requirements. Selected IT administrators will be granted controlled administrative access for support and maintenance activities. Access from other user groups should be denied by default unless explicitly approved. Firewall rules or access control lists should be used to enforce the segmentation policy, and logging should be enabled for sensitive access attempts."
        },
        {
            "instruction": "Generate a professional note for IP addressing design.",
            "input": "Sales uses 10.10.10.0/24, Finance uses 10.10.20.0/24, and IT uses 10.10.30.0/24.",
            "output": "The IP addressing design assigns a dedicated subnet to each department. The Sales department will use subnet 10.10.10.0/24, the Finance department will use subnet 10.10.20.0/24, and the IT department will use subnet 10.10.30.0/24. This structure aligns with the VLAN segmentation design and simplifies route management, DHCP scope planning, troubleshooting, and future expansion."
        },
        {
            "instruction": "Generate a professional documentation section for redundancy.",
            "input": "The design includes two core switches and redundant uplinks from access switches.",
            "output": "The network redundancy design includes two core switches and redundant uplinks from the access layer to reduce the impact of a single device or link failure. Access switches should connect to both core or distribution devices where supported by the design. Spanning Tree Protocol, link aggregation, or first-hop redundancy protocols may be used depending on the final architecture. This approach improves network availability and supports continued operation during planned maintenance or unexpected failures."
        },
        {
            "instruction": "Generate a professional note for first-hop redundancy.",
            "input": "Gateway redundancy is required for user VLANs.",
            "output": "First-hop redundancy should be implemented to provide resilient default gateway services for user VLANs. Technologies such as HSRP, VRRP, or an equivalent platform-specific mechanism can be used to provide a virtual gateway IP address. If one gateway device fails, the standby device can take over forwarding responsibilities, reducing user impact and improving network availability."
        },
        {
            "instruction": "Generate troubleshooting steps for OSPF neighbor failure.",
            "input": "Two routers connected on the same link are not forming an OSPF neighbor relationship.",
            "output": "First, verify Layer 1 and Layer 2 connectivity between the routers. Confirm that both router interfaces are up and assigned to the correct IP subnet. Check that OSPF is enabled on both interfaces and that the interfaces are placed in the correct OSPF area. Validate that hello and dead timers match on both sides. Confirm that authentication settings match if OSPF authentication is enabled. Also check for passive-interface configuration, MTU mismatch, network type mismatch, and ACLs that may block OSPF packets."
        },
        {
            "instruction": "Generate a professional note for route summarization.",
            "input": "The branch networks should be summarized before advertisement to the HQ router.",
            "output": "Route summarization should be applied where appropriate to reduce the number of routing entries advertised to the headquarters router. Summarizing branch networks can simplify the routing table, reduce routing protocol overhead, and improve overall route stability. The summary range must be planned carefully to avoid including networks that should not be advertised through the same path."
        },
        {
            "instruction": "Explain STP in simple technical language for a network engineer.",
            "input": "",
            "output": "STP, or Spanning Tree Protocol, is used in Layer 2 networks to prevent switching loops. When redundant links exist between switches, STP blocks selected paths to create a loop-free topology. If an active link fails, STP can recalculate the topology and unblock a backup path. This helps maintain network availability while preventing broadcast storms and MAC address table instability."
        },
        {
            "instruction": "Generate troubleshooting steps for STP blocking issue.",
            "input": "A VLAN is not passing traffic through one uplink because STP is blocking the port.",
            "output": "First, verify whether STP is intentionally blocking the port to prevent a Layer 2 loop. Review the STP topology for the affected VLAN, including root bridge placement, port roles, and port states. Confirm that the expected switch is acting as the root bridge. Check for redundant links, inconsistent VLAN allowed lists, and unexpected topology changes. If the blocked path is not expected, adjust STP priority, link design, or trunk configuration according to the approved network design."
        },
        {
            "instruction": "Generate a professional note for access control list design.",
            "input": "Only IT administrators should access network device management interfaces.",
            "output": "Access to network device management interfaces should be restricted to authorized IT administrators only. Access control lists should be applied to management services such as SSH, HTTPS, and SNMP where supported. Management access should originate only from approved management subnets. This reduces the risk of unauthorized administrative access and supports compliance with security best practices."
        },
        {
            "instruction": "Generate a professional documentation section for management VLAN.",
            "input": "Switches and routers will use a dedicated management VLAN for administrative access.",
            "output": "A dedicated management VLAN will be used for administrative access to network infrastructure devices such as switches and routers. This VLAN should be separated from regular user traffic and protected using access control policies. Only authorized management stations or administrator subnets should be allowed to access device management services. This design improves security, simplifies monitoring, and provides a controlled path for network administration."
        },
        {
            "instruction": "Generate a professional note for SNMP monitoring.",
            "input": "The monitoring system will use SNMP to collect device health and interface statistics.",
            "output": "SNMP will be used by the monitoring system to collect operational information from network devices. The monitored data should include device availability, interface status, traffic utilization, CPU usage, memory usage, and error counters. Secure SNMP versions and restricted community or credential access should be used according to the organization's security policy. SNMP access should be limited to the approved monitoring server."
        },
        {
            "instruction": "Rewrite the following note professionally.",
            "input": "Only NMS server can access SNMP on switches.",
            "output": "SNMP access on the switches will be restricted to the approved Network Management System server. This control ensures that monitoring data can be collected by the authorized platform while preventing unauthorized SNMP access from other sources."
        },
        {
            "instruction": "Generate troubleshooting steps for internet access failure.",
            "input": "Users can reach the default gateway but cannot browse the internet.",
            "output": "First, verify that users can resolve DNS names and reach external IP addresses. Test connectivity to the default gateway, firewall, and ISP next hop. Check the routing table to confirm that a default route exists toward the internet edge. Review firewall and NAT policies to ensure internal users are allowed to access the internet and that source NAT is applied correctly. If DNS fails but IP connectivity works, review DNS server configuration and reachability."
        },
        {
            "instruction": "Generate a professional documentation section for NAT.",
            "input": "Internal users need internet access through the firewall public IP address.",
            "output": "NAT will be configured on the firewall to allow internal users to access the internet using the firewall's public IP address. Source NAT or PAT should translate internal private IP addresses to the approved public address when traffic exits toward the internet. NAT policies should be aligned with firewall security rules to ensure that only authorized internal networks are allowed outbound access. NAT behavior should be validated during post-implementation testing."
        },
        {
            "instruction": "Generate a professional note for DNS design.",
            "input": "Users should use internal DNS servers for company resources and internet name resolution.",
            "output": "User devices should be configured to use the approved internal DNS servers for name resolution. Internal DNS servers will resolve company resources and forward external queries to upstream DNS resolvers where required. DHCP scopes should provide the correct DNS server addresses to user devices. This design supports centralized DNS control, consistent name resolution, and easier troubleshooting."
        },
        {
            "instruction": "Suggest troubleshooting steps for DNS issue.",
            "input": "Users can ping external IP addresses but cannot browse websites by name.",
            "output": "First, verify the DNS server addresses configured on the affected user devices. Test name resolution using tools such as nslookup or dig. Confirm that the internal DNS servers are reachable from the user VLAN. Check whether the DNS servers can resolve external domains or forward queries to upstream resolvers. Review firewall rules to ensure DNS traffic is allowed between users and DNS servers. If only specific domains fail, check DNS records, forwarding rules, or filtering policies."
        },
        {
            "instruction": "Generate a professional documentation section for wireless guest access.",
            "input": "Guests need Wi-Fi access to the internet only. They must not access internal corporate resources.",
            "output": "Guest wireless access will be provided using a dedicated guest SSID mapped to a separate guest VLAN. Guest users should receive IP addressing from a dedicated DHCP scope and should be routed toward the internet through the firewall. Access from the guest VLAN to internal corporate networks should be denied by default. Security policies, captive portal requirements, bandwidth controls, and session limitations should be applied according to the organization's guest access policy."
        },
        {
            "instruction": "Generate a professional note for network documentation handover.",
            "input": "The project team must give the operations team final diagrams, IP addressing, VLAN list, routing details, and device configurations.",
            "output": "The project handover should include all required network documentation for operational support. This should include final network diagrams, IP addressing tables, VLAN assignments, routing details, firewall policy information, device configuration backups, and test results. Providing complete handover documentation ensures that the operations team can support, troubleshoot, and maintain the network effectively after project closure."
        },
        {
            "instruction": "Generate a professional documentation section for change management.",
            "input": "Network changes must be approved, scheduled, implemented during a maintenance window, and documented.",
            "output": "All network changes should follow the approved change management process. Changes must be reviewed and approved before implementation, scheduled during an agreed maintenance window, and communicated to affected stakeholders. The implementation team should prepare a detailed change plan, validation steps, and rollback procedure. After completion, the change results and final configuration should be documented for audit and operational reference."
        },
        {
            "instruction": "Generate a professional note for backup before implementation.",
            "input": "Take backup before changing switch and router configuration.",
            "output": "Before implementing any configuration changes, the current switch and router configurations should be backed up and verified. These backups provide a recovery point if unexpected issues occur during the change. Backup files should be stored securely and labeled with the device name, date, and change reference for easy identification."
        },
        {
            "instruction": "Generate a professional note for post-implementation validation.",
            "input": "After implementation, test VLANs, routing, DHCP, DNS, internet, and application access.",
            "output": "Post-implementation validation should be performed to confirm that the network is operating as expected. The validation should include VLAN connectivity, inter-VLAN routing, DHCP address assignment, DNS resolution, internet access, and access to required business applications. Any failed test should be documented, investigated, and resolved before final handover."
        },
        {
            "instruction": "Generate troubleshooting steps for wrong VLAN assignment.",
            "input": "A user is connected to the network but receives an IP address from the wrong subnet.",
            "output": "First, identify the switch and port where the user device is connected. Check the access VLAN assigned to the port and compare it with the expected department VLAN. Verify that the VLAN exists and is active on the switch. If the port is connected through an IP phone or intermediate device, confirm the data and voice VLAN configuration. After correcting the VLAN assignment, renew the user's DHCP lease and test connectivity to the correct default gateway."
        },
        {
            "instruction": "Generate a professional note for voice VLAN design.",
            "input": "IP phones and PCs share the same access switch port. Voice traffic should be separated from data traffic.",
            "output": "Voice VLAN configuration should be used when IP phones and user PCs share the same access switch port. The IP phone should place voice traffic into the dedicated voice VLAN, while the connected PC should remain in the assigned data VLAN. This separation improves traffic classification, simplifies QoS policy application, and helps maintain voice quality across the network."
        },
        {
            "instruction": "Generate a professional documentation section for QoS.",
            "input": "Voice and video traffic should be prioritized over normal data traffic.",
            "output": "Quality of Service should be implemented to prioritize latency-sensitive traffic such as voice and video over normal data traffic. Traffic classification and marking should be applied at the network edge where possible. Network devices should be configured to honor or apply the appropriate markings and prioritize critical real-time traffic during congestion. QoS policies should be validated to ensure that business-critical applications receive the required performance."
        },
        {
            "instruction": "Explain why documentation should avoid unsupported assumptions.",
            "input": "The engineer is writing an LLD based on limited customer requirements.",
            "output": "Technical documentation should avoid unsupported assumptions because inaccurate assumptions can lead to incorrect designs, implementation risks, and customer misunderstanding. If a requirement is not confirmed, the document should clearly state that it requires validation. This improves document accuracy, reduces project risk, and ensures that the final design is aligned with approved customer requirements."
        },
        {
            "instruction": "Generate a professional clarification note for missing requirements.",
            "input": "The customer did not provide VLAN IDs, IP subnets, firewall rules, or routing protocol preference.",
            "output": "Several design details require confirmation before finalizing the low-level design. The customer should confirm the required VLAN IDs, IP subnet allocation, firewall access rules, and routing protocol preference. Until these details are confirmed, the design should remain at a high-level stage and avoid assuming implementation-specific values."
        },
        {
            "instruction": "Generate a professional note for assumptions section in an LLD.",
            "input": "VLAN IDs and IP subnets are assumed based on current planning information and require customer confirmation.",
            "output": "The VLAN IDs and IP subnet assignments included in this document are based on the current planning information available at the time of writing. These values should be reviewed and confirmed by the customer before implementation. Any changes to VLAN IDs or IP addressing may require updates to switch configuration, DHCP scopes, firewall policies, and routing design."
        }
    ]

    save_jsonl(records, OUTPUT_FILE)

    print(f"Custom dataset generated successfully.")
    print(f"Total records: {len(records)}")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()