# NYC 311 data dictionary

One row per source field, linked to its business term and data quality rule.

| field_name | business_term | data_type | format_or_allowed_values | nullable | example | dq_rule | sensitivity |
|---|---|---|---|---|---|---|---|
| unique_key | Service Request ID | string | Numeric string, unique | No | 70957056 | DQ-01; DQ-02 | Public |
| created_date | Created Date | timestamp | YYYY-MM-DDTHH:MM:SS.fff (New York local) | No | 2026-11-01T00:00:16.000 | DQ-03; DQ-14 | Public |
| closed_date | Closed Date | timestamp | YYYY-MM-DDTHH:MM:SS.fff, >= created_date | Yes (until Closed) | 2026-11-01T00:50:01.000 | DQ-10; DQ-11; DQ-12; DQ-14 | Public |
| agency | Responding Agency | string | Agency acronym from reference list | No | NYPD |  | Public |
| agency_name | Agency Name | string | Full agency name (1:1 with agency) | No | New York City Police Department |  | Public |
| complaint_type | Complaint Type | string | Reference list | No | Noise - Residential |  | Public |
| descriptor | Descriptor | string | Reference list per complaint type | Yes | Loud Music/Party |  | Public |
| location_type | Location Type | string | Reference list | Yes | Residential Building/House |  | Public |
| incident_zip | Incident ZIP | string | 5 digits, NYC prefixes 100-104 and 110-116 | Yes | 11205 | DQ-05; DQ-06 | Public |
| incident_address | Incident Address | string | Free text street address | Yes | 85 RYERSON STREET |  | Restricted |
| city | City | string | USPS city or neighborhood name | Yes | BROOKLYN |  | Public |
| status | Request Status | string | Open, Assigned, In Progress, Pending, Closed | No | Closed | DQ-09; DQ-11; DQ-12 | Public |
| resolution_action_updated_date | Resolution Update Date | timestamp | YYYY-MM-DDTHH:MM:SS.fff | Yes | 2026-11-01T00:50:07.000 |  | Public |
| community_board | Community Board | string | NN BOROUGH (district number + borough) | No | 02 BROOKLYN | DQ-13 | Public |
| borough | Borough | string | BRONX, BROOKLYN, MANHATTAN, QUEENS, STATEN ISLAND | No | BROOKLYN | DQ-04; DQ-13 | Public |
| open_data_channel_type | Submission Channel | string | ONLINE, MOBILE, PHONE, OTHER, UNKNOWN | No | ONLINE |  | Public |
| latitude | Incident Coordinates | decimal | 40.49 to 40.92 | Yes | 40.6949874121987 | DQ-07; DQ-08 | Restricted |
| longitude | Incident Coordinates | decimal | -74.27 to -73.68 | Yes | -73.96526526493703 | DQ-07; DQ-08 | Restricted |
