# NYC 311 business glossary

Sample glossary for the public NYC 311 Service Requests dataset. Owner and steward are roles, not people. `dq_rule` links to [the data quality rules](../nyc311-data-quality/rules/nyc311_rules.yaml).

| term_id | term | definition | owner_role | steward_role | source_field | dq_rule | sensitivity | status |
|---|---|---|---|---|---|---|---|---|
| BG-001 | Service Request | A single report or request submitted to 311 about a non-emergency issue, identified by one Service Request ID. | 311 Program Owner | 311 Data Steward | unique_key | DQ-01; DQ-02 | Public | Approved |
| BG-002 | Service Request ID | The system-generated identifier that uniquely identifies one service request across its lifecycle. | 311 Program Owner | 311 Data Steward | unique_key | DQ-01; DQ-02 | Public | Approved |
| BG-003 | Created Date | The date and time the service request was logged, in New York local time. | 311 Program Owner | 311 Data Steward | created_date | DQ-03; DQ-14 | Public | Approved |
| BG-004 | Closed Date | The date and time the responding agency closed the service request. Empty while the request is not Closed. | Agency Data Owner | Agency Data Steward | closed_date | DQ-10; DQ-11; DQ-12; DQ-14 | Public | Approved |
| BG-005 | Request Status | The lifecycle stage of a service request: Open, Assigned, In Progress, Pending or Closed. | Agency Data Owner | Agency Data Steward | status | DQ-09; DQ-11; DQ-12 | Public | Approved |
| BG-006 | Responding Agency | The city agency accountable for resolving the request, recorded as an agency acronym. | 311 Program Owner | Reference Data Steward | agency |  | Public | Approved |
| BG-007 | Agency Name | The full name of the responding agency. One agency acronym maps to exactly one agency name. | 311 Program Owner | Reference Data Steward | agency_name |  | Public | Approved |
| BG-008 | Complaint Type | The top-level category of the issue reported, such as Noise - Residential or Street Light Condition. | 311 Program Owner | Reference Data Steward | complaint_type |  | Public | Approved |
| BG-009 | Descriptor | The sub-category that adds detail to the complaint type. | 311 Program Owner | Reference Data Steward | descriptor |  | Public | In review |
| BG-010 | Location Type | The kind of place where the issue occurred, such as Residential Building or Street/Sidewalk. | Agency Data Owner | Agency Data Steward | location_type |  | Public | In review |
| BG-011 | Incident ZIP | The 5-digit USPS ZIP code of the incident location. | 311 Program Owner | Location Data Steward | incident_zip | DQ-05; DQ-06 | Public | Approved |
| BG-012 | Incident Address | The street address of the incident. Can point to a private residence, so handle as personal location data in downstream use. | 311 Program Owner | Location Data Steward | incident_address |  | Restricted | Approved |
| BG-013 | Borough | One of the five NYC boroughs where the incident occurred: Bronx, Brooklyn, Manhattan, Queens or Staten Island. | 311 Program Owner | Location Data Steward | borough | DQ-04; DQ-13 | Public | Approved |
| BG-014 | Community Board | The community district for the incident location, written as a district number followed by the borough name. | 311 Program Owner | Location Data Steward | community_board | DQ-13 | Public | Approved |
| BG-015 | Incident Coordinates | The latitude and longitude of the incident location (WGS 84). | 311 Program Owner | Location Data Steward | latitude; longitude | DQ-07; DQ-08 | Restricted | Approved |
| BG-016 | Submission Channel | How the request reached 311: Online, Mobile, Phone, Other or Unknown. | 311 Program Owner | 311 Data Steward | open_data_channel_type |  | Public | Approved |
| BG-017 | Resolution Update Date | The date and time the agency last updated the resolution on the request. | Agency Data Owner | Agency Data Steward | resolution_action_updated_date |  | Public | In review |
| BG-018 | Time to Close | Derived metric: Closed Date minus Created Date, for Closed requests only. Negative values are data quality defects. | 311 Performance Owner | 311 Data Steward | closed_date - created_date | DQ-10 | Public | Approved |
| BG-019 | Aged Open Request | Derived metric: a request that is not Closed more than 30 days after its Created Date. | 311 Performance Owner | Agency Data Steward | status; created_date | DQ-15 | Public | Proposed |
