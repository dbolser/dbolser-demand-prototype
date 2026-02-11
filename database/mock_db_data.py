#DUMMY DATA

#ORGS

ORGS = set({'94c97924-f612-43e2-92fe-59f5d87d4d58',
        'ad79b8cf-96ee-4f3c-b264-3919c5541d72',
        'c4a0918d-0645-4ff8-9160-410a04e60e06'})


#RECORDS

RECORD_01_UUID = "8eab9c1c-4d7d-4f94-83b4-d6a3e203887a"
RECORD_01 = {
    "title":"Sha Index Advantage Suite",
    "summary":"A remote sensing-derived spectral index specifically designed to detect surface manifestations of subsurface natural hydrogen seepage.",
    "metadata":{
                "contact":"Jonathan Tyler",
                "contact_email":"jonathan.tyler@utah.edu",
                "contact_phone":"801-587-0515",
                "organization":"university of utah",
                "org_id":"U-9120",
                "category":"energy",
                "researchers":["BRYONY RICHARDS"],
                "url":"https://technologylicensing.utah.edu/available-technologies/U-9120"
                }
    }


RECORD_02_UUID = "e708fcab-09af-4396-b6da-a1d935c8f706"
RECORD_02 = {
    "title":"Innovative Production And Separation Methodology For Copper-64 (cu-64)",
    "summary":"new method to optimize and standardize the production and separation of Cu-64, enhancing its availability and uniformity across different sites.",
    "metadata":{
                "contact":"Lucia Irazabal",
                "contact_email":"lu.irazabal@utah.edu",
                "organization":"university of utah",
                "org_id":"U-8950",
                "category":"Research Tools",
                "researchers":["Jeffrey Yap","BRANDON BUCKWAY","AIDAN BENDER","MARK STUFFLEBEAM"],
                "url":"https://technologylicensing.utah.edu/available-technologies/U-8950"
                }
    }

RECORD_03_UUID = "9d572a99-2f7e-4d2a-a38d-9c5d56589ceb"
RECORD_03 = {
    "title":"Innovative Electrode Regeneration Technique For Electrochemical Synthesis",
    "summary":" This technology introduces a novel approach to combat electrode deactivation in industrial electrochemical processes through dynamic AC cycling.",
    "metadata":{
                "contact":"Jonathan Tyler",
                "contact_email":"jonathan.tyler@utah.edu",
                "contact_phone":"801-587-0515",
                "organization":"university of utah",
                "org_id":"U-8814",
                "category":"Chemical",
                "researchers":["LONG LUO","DIPTANGSHU DATTA MAL"],
                "url":"https://technologylicensing.utah.edu/available-technologies/U-8814",
                "link":"https://luo.chem.utah.edu/research/"
                }
    }


RECORDS = {}
RECORDS[RECORD_01_UUID] = RECORD_01
RECORDS[RECORD_02_UUID] = RECORD_02
RECORDS[RECORD_03_UUID] = RECORD_03


# PORTFOLIOS

PORTFOLIO_01_UUID = "05e5a5cb-72db-4929-ab3c-3bd46bb47129"
PORTFOLIO_01 = {
                'records':["8eab9c1c-4d7d-4f94-83b4-d6a3e203887a"],
                'org_uuid':"94c97924-f612-43e2-92fe-59f5d87d4d58"}

PORTFOLIO_02_UUID = "3b63de57-e5f1-4185-a533-9e4f4388b5df"
PORTFOLIO_02 = {
                'records':["8eab9c1c-4d7d-4f94-83b4-d6a3e203887a","e708fcab-09af-4396-b6da-a1d935c8f706"],
                'org_uuid':"ad79b8cf-96ee-4f3c-b264-3919c5541d72"}

PORFOLIOS = {}
PORFOLIOS[PORTFOLIO_01_UUID] = PORTFOLIO_01
PORFOLIOS[PORTFOLIO_02_UUID] = PORTFOLIO_02


# SOURCES

DEMAND_SOURCES = {}
DEMAND_SOURCES['efc9689c-b321-400a-bf7a-361f73e718df'] = {"name": "Grants.Gov", "metadata": {"type": "Internal"}}
DEMAND_SOURCES['e041b127-eff0-4542-a0fe-d3fc19e7165a'] =  { "name": "SBIR.GOV", "metadata": {"type": "Internal"}}
DEMAND_SOURCES['ad3b7f15-acaa-48fe-a679-630981b01dbf'] = {"name": "UKIR", "metadata": {"type": "Internal"}}

# REPORT TYPES

REPORT_TYPES = {}
REPORT_TYPES['e7eaf03d-d290-49c7-b2eb-e31b01ce2fba'] = {"name":"Executive"}
REPORT_TYPES['a8852e41-d888-403a-9cae-d3e893d5d528'] = {"name":"Detailed"}


# SAMPLE PORTFOLIO SCORE

SCORES_PORTFOLIO_R01 = {
    "uuid":"8eab9c1c-4d7d-4f94-83b4-d6a3e203887a",
    "scores":{"total":0.81,"market":0.72,"competitive":0.63,"funding":0.54},
    "title": "Sha Index Advantage Suite",
    "summary": "A remote sensing-derived spectral index specifically designed to detect surface manifestations of subsurface natural hydrogen seepage.",
    "references": [
        {
            "uuid":"'445f24c3-9f0f-4d5e-9e57-0495c48e3373'",
            "title": "Cooperative Ecosystem Studies Unit, Colorado Plateau CESU",
            "summary": {
                "summary": "The U.S. Geological Survey (Department of the Interior) issued a Cooperative Ecosystem Studies Unit program opportunity for the Colorado Plateau CESU to conduct research using remotely sensed satellite imagery in combination with hydrological and geological data to map groundwater resources. Deliverables include digital image maps for the area of interest showing potential shallow groundwater, plus the PSGW (Potential Shallow Ground Water) model and a Potential Infiltration (PI) map under a cooperative agreement with CESU partners. Eligible recipients must be CESU-participating partners, with an award ceiling of $1,000,000, a close date of 2020-06-19, and an archive date of 2020-09-03."
            },
            "date": "2020-06-03",
            "score": 0.470327970034065,
            "source_uuid":"efc9689c-b321-400a-bf7a-361f73e718df",
            "source_name":"Grants.Gov"
        },
        {
            "uuid":"7541dcbc-3fa2-43ee-b7ee-cb583901b32c",
            "title": "RFI on Geologic Hydrogen Resource Exploration",
            "summary": {
                "summary": "ARPA-E (DOE) issued an RFI on Geologic Hydrogen Resource Exploration (DE-FOA-0003494). The notice solicits input to inform potential future programs focused on detecting and evaluating subsurface hydrogen resources, with no current funding opportunity or NOFO. It outlines exploration technologies, detection accuracy, cost reduction, and geologic processes like serpentinization or radiolysis; the RFI is public and responses due by 2024-12-02."
            },
            "date": "2024-11-04",
            "score": 0.4587114293232087,
            "source_uuid":"efc9689c-b321-400a-bf7a-361f73e718df",
            "source_name":"Grants.Gov"
        },
        {
            "uuid":"20fcb991-3cb2-40a4-8ebb-7312ed3011fd",
            "title": "Cooperative Ecosystem Studies Unit, Colorado Plateau CESU",
            "summary": {
                "summary": "The USGS Colorado Plateau CESU program invites a partner to continue groundwater resource mapping using remotely sensed satellite imagery with hydrological and geological data. Deliverables include digital image maps of study areas and the PSGW model plus a Potential Infiltration (PI) map. The opportunity provides a cooperative agreement with an award ceiling of $115,768 for a single award."
            },
            "date": "2019-04-15",
            "score": 0.4550507949436454,
            "source_uuid":"efc9689c-b321-400a-bf7a-361f73e718df",
            "source_name":"Grants.Gov"
        },
        {
            "uuid":"20fcb991-3cb2-40a4-8ebb-7312ed3011fd",
            "title": "Development of Technologies for Sensing, Analyzing, and Utilizing Novel Subsurface Signals in Support of the Subsurface Technology and Engineering (SubTER) Crosscut Initiative",
            "summary": {
                "summary": "The Department of Energy's DOE-NETL issued a discretionary FOA (DE-FOA-0001445) under the SubTER Crosscut Initiative to fund sensing, analyzing, and utilizing novel subsurface signals. The program aims to deploy prototype carbon storage Monitoring, Verification and Accounting technologies in operational environments and to identify subsurface signals for characterization and imaging relevant to geothermal exploration. Funding includes cooperative agreements with cost sharing, a total program funding of about $9 million across roughly four awards, with award ranges from $500,000 to $2.5 million."
            },
            "date": "2016-03-07",
            "score": 0.45079711750736684,
            "source_uuid":"efc9689c-b321-400a-bf7a-361f73e718df",
            "source_name":"Grants.Gov"
        }
    ]
}

SCORES_PORTFOLIO_R02 = {
    "uuid":"e708fcab-09af-4396-b6da-a1d935c8f706",
    "scores":{"total":0.76,"market":0.33,"competitive":0.31,"funding":0.44},
    "title": "Innovative Production And Separation Methodology For Copper-64 (cu-64)",
    "summary": "New method to optimize and standardize the production and separation of Cu-64, enhancing its availability and uniformity across different sites.",
    "references": [
        {
            "uuid":"7c5502f0-2133-45f3-b1c3-9909078b4522",
            "title": "Process Scale-Up and Optimization/Efficiency Improvements for Rare Earth Elements (REE) and Critical Materials (CM) Recovery from United States Coal-Based Resources",
            "summary": {
                "summary": "DOE-NETL issued a Funding Opportunity Announcement to solicit applications for scale-up and optimization of rare earth element (REE) and critical materials (CM) extraction from U.S. coal-based resources, including novel and conventional approaches. The FOA defines two Areas of Interest (AOIs) covering bench-scale to pilot-scale production and efficiency improvements for REE/CM recovery, with cooperative agreements and cost-sharing. The program totals up to $20 million, with an award ceiling of $5 million per award, and closed in 2019 (archived)."
            },
            "date": "2018-12-12",
            "score": 0.44975071993058374,
            "source_uuid":"efc9689c-b321-400a-bf7a-361f73e718df",
            "source_name":"Grants.Gov"
        },
        {
            "uuid":"6675c6b-10e7-475b-ac2f-3737dc6deed9",
            "title": "Research, Development and Training in Isotope Production",
            "summary": {
                "summary": "DOE's Office of Nuclear Physics issued a grant opportunity for R&D and training in isotope production to develop novel methods for producing and separating isotopes for medicine, science, and security. It targeted education and training of personnel and anticipated 6 awards with awards between $500k and $1.5M, funded by roughly $3M total program funding. The opportunity is now archived, with close date April 18, 2011 and archive date July 23, 2011."
            },
            "date": "2011-01-24",
            "score": 0.42360024907379235,
            "source_uuid":"efc9689c-b321-400a-bf7a-361f73e718df",
            "source_name":"Grants.Gov"
        }
    ]
}

#07-Get Portfolio Scores


ANALYIS_RESULTS_01_UUID = 'f8e6c61e-aaa2-44bc-b11f-048a22c71df8'
ANALYIS_RESULTS_01 = [SCORES_PORTFOLIO_R01]
ANALYIS_RESULTS_02_UUID = '333f40dd-6f9b-42d7-a463-287c6eed7a2e'
ANALYIS_RESULTS_02 = [SCORES_PORTFOLIO_R01,SCORES_PORTFOLIO_R02]

ANALYSIS_RESULTS = {}
ANALYSIS_RESULTS[ANALYIS_RESULTS_01_UUID] = {
                                            "status":"complete",
                                            "org_uuid":"94c97924-f612-43e2-92fe-59f5d87d4d58",
                                            "portfolio_uuid":"05e5a5cb-72db-4929-ab3c-3bd46bb47129",
                                            "sources":['efc9689c-b321-400a-bf7a-361f73e718df'],
                                            "analysis_results":ANALYIS_RESULTS_01
                                        }
ANALYSIS_RESULTS[ANALYIS_RESULTS_02_UUID] = {
                                            "status":"complete",
                                            "org_uuid":"ad79b8cf-96ee-4f3c-b264-3919c5541d72",
                                            "portfolio_uuid":"3b63de57-e5f1-4185-a533-9e4f4388b5df",
                                            "sources":['efc9689c-b321-400a-bf7a-361f73e718df'],
                                            "analysis_results":ANALYIS_RESULTS_02
                                        }


# 09 - Generate report / 10 - Fetch report

# Executive sample

EXECUTIVE_EXAMPLE ={
                    "executive_summary":"The Sha Index Advantage Suite is a high-performing remote sensing solution (Total Score: 0.81) that utilizes a specialized Spectral Hydrogen Alteration (SHA) Index to identify subsurface natural hydrogen seepage by detecting subtle surface mineral and vegetation anomalies. Highly aligned with current energy transition trends, the suite addresses a critical market gap highlighted by recent DOE (ARPA-E) and USGS initiatives—specifically the need for low-cost, scalable exploration technologies to locate white hydrogen resources—while demonstrating strong technical viability through its ability to map characteristic features like fairy circle depressions across diverse climatic environments."
}

#Detailed example RD is report details

RD = [
{
    "uuid":"8eab9c1c-4d7d-4f94-83b4-d6a3e203887a",
    "scores":{"total":0.81,"market":0.72,"competitive":0.63,"funding":0.54},
    "title": "Sha Index Advantage Suite",
    "summary": "A remote sensing-derived spectral index specifically designed to detect surface manifestations of subsurface natural hydrogen seepage.",
    "references": [
        {
            "uuid":"'445f24c3-9f0f-4d5e-9e57-0495c48e3373'",
            "title": "Cooperative Ecosystem Studies Unit, Colorado Plateau CESU",
            "summary": {
                "summary": "The U.S. Geological Survey (Department of the Interior) issued a Cooperative Ecosystem Studies Unit program opportunity for the Colorado Plateau CESU to conduct research using remotely sensed satellite imagery in combination with hydrological and geological data to map groundwater resources. Deliverables include digital image maps for the area of interest showing potential shallow groundwater, plus the PSGW (Potential Shallow Ground Water) model and a Potential Infiltration (PI) map under a cooperative agreement with CESU partners. Eligible recipients must be CESU-participating partners, with an award ceiling of $1,000,000, a close date of 2020-06-19, and an archive date of 2020-09-03.",
                "concise_summary": "USGS CESU grant for groundwater mapping using satellite imagery and hydrological data, delivering PSGW and PI models; up to $1M.",
                "products": [
                    "Digital image maps showing potential groundwater resources (AOI)",
                    "PSGW (Potential Shallow Ground Water) model",
                    "Potential Infiltration (PI) map"
                ],
                "technologies": [
                    "Remote sensing (satellite imagery)",
                    "GIS-based mapping",
                    "Groundwater modeling (PSGW, PI)"
                ],
                "markets": [
                    "Federal government agencies",
                    "Colorado Plateau CESU partner institutions",
                    "Academic/research organizations"
                ],
                "industry": [
                    "Environmental science",
                    "Hydrogeology",
                    "Geospatial technology",
                    "Remote sensing"
                ],
                "key_contacts": [
                    "Faith Graves (Contract Specialist), fgraves@usgs.gov, 703-648-7356"
                ],
                "key_dates": [
                    "2020-06-03",
                    "2020-06-19",
                    "2020-09-03"
                ],
                "grant_value": "Up to 1,000,000 USD"
            },
            "date": "2020-06-03",
            "score": 0.470327970034065,
            "source_uuid":"efc9689c-b321-400a-bf7a-361f73e718df",
            "source_name":"Grants.Gov"
        },
        {
            "uuid":"7541dcbc-3fa2-43ee-b7ee-cb583901b32c",
            "title": "RFI on Geologic Hydrogen Resource Exploration",
            "summary": {
                "summary": "ARPA-E (DOE) issued an RFI on Geologic Hydrogen Resource Exploration (DE-FOA-0003494). The notice solicits input to inform potential future programs focused on detecting and evaluating subsurface hydrogen resources, with no current funding opportunity or NOFO. It outlines exploration technologies, detection accuracy, cost reduction, and geologic processes like serpentinization or radiolysis; the RFI is public and responses due by 2024-12-02.",
                "concise_summary": "ARPA-E's RFI seeks input on geologic hydrogen exploration technologies; no funding opportunity exists presently; responses due Dec 2, 2024 only.",
                "products": [
                    "Geologic Hydrogen Resource Exploration technologies",
                    "Exploration methodologies for subsurface hydrogen detection",
                    "Hydrogen resource characterization techniques"
                ],
                "technologies": [
                    "subsurface hydrogen detection technologies",
                    "geophysical exploration methods",
                    "reservoir characterization methodologies",
                    "monitoring and site assessment tools"
                ],
                "markets": [
                    "Energy research and development",
                    "Hydrogen resource exploration sector",
                    "Offshore and onshore geology and mining industries"
                ],
                "industry": [
                    "Energy",
                    "Hydrogen economy",
                    "Geoscience and subsurface engineering",
                    "Public sector research"
                ],
                "key_contacts": [
                    "ARPA-E CO arpa-e-co@hq.doe.gov",
                    "ARPA-E-RFI@hq.doe.gov",
                    "ARPA-E eXCHANGE"
                ],
                "key_dates": [
                    "2024-11-04T19:36:54+00:00",
                    "2024-12-02",
                    "2025-03-03",
                    "2024-11-04"
                ],
                "grant_value": "N/A (RFI; not a funding opportunity)"
            },
            "date": "2024-11-04",
            "score": 0.4587114293232087,
            "source_uuid":"efc9689c-b321-400a-bf7a-361f73e718df",
            "source_name":"Grants.Gov"
        },
        {
            "uuid":"20fcb991-3cb2-40a4-8ebb-7312ed3011fd",
            "title": "Cooperative Ecosystem Studies Unit, Colorado Plateau CESU",
            "summary": {
                "summary": "The USGS Colorado Plateau CESU program invites a partner to continue groundwater resource mapping using remotely sensed satellite imagery with hydrological and geological data. Deliverables include digital image maps of study areas and the PSGW model plus a Potential Infiltration (PI) map. The opportunity provides a cooperative agreement with an award ceiling of $115,768 for a single award.",
                "concise_summary": "USGS CESU Plateau funds a partner to map groundwater potential via remote sensing; PSGW and PI maps; up to $115,768.",
                "products": [
                    "Digital image maps showing potential shallow groundwater for the AOI",
                    "Potential Shallow Ground Water (PSGW) model",
                    "Potential Infiltration (PI) map"
                ],
                "technologies": [
                    "Remotely sensed satellite imagery analysis",
                    "Digital image mapping",
                    "Hydrological data integration",
                    "Modeling PSGW and PI"
                ],
                "markets": [
                    "Water resources management",
                    "Hydrogeology research",
                    "Environmental monitoring",
                    "Geoscience applications"
                ],
                "industry": [
                    "Geoscience",
                    "Remote sensing",
                    "Hydrology",
                    "Earth science"
                ],
                "key_contacts": [
                    "Faith Graves, Contract Specialist, fgraves@usgs.gov, 703-648-7356"
                ],
                "key_dates": [
                    "Created: 2019-04-15T16:34:16+00:00",
                    "Post date: 2019-04-15",
                    "Close date: 2019-04-29",
                    "Archive date: 2019-07-15"
                ],
                "grant_value": "Up to $115,768 (estimated total program funding: $115,768)"
            },
            "date": "2019-04-15",
            "score": 0.4550507949436454,
            "source_uuid":"efc9689c-b321-400a-bf7a-361f73e718df",
            "source_name":"Grants.Gov"
        },
        {
            "uuid":"20fcb991-3cb2-40a4-8ebb-7312ed3011fd",
            "title": "Development of Technologies for Sensing, Analyzing, and Utilizing Novel Subsurface Signals in Support of the Subsurface Technology and Engineering (SubTER) Crosscut Initiative",
            "summary": {
                "summary": "The Department of Energy's DOE-NETL issued a discretionary FOA (DE-FOA-0001445) under the SubTER Crosscut Initiative to fund sensing, analyzing, and utilizing novel subsurface signals. The program aims to deploy prototype carbon storage Monitoring, Verification and Accounting technologies in operational environments and to identify subsurface signals for characterization and imaging relevant to geothermal exploration. Funding includes cooperative agreements with cost sharing, a total program funding of about $9 million across roughly four awards, with award ranges from $500,000 to $2.5 million.",
                "concise_summary": "DOE-NETL solicited cooperative agreements to deploy MVA tech for carbon storage and subsurface signals, funding up to $2.5M per award.",
                "products": [
                    "prototype carbon storage Monitoring, Verification and Accounting technologies",
                    "subsurface sensing and analysis tools",
                    "subsurface imaging solutions for geothermal exploration"
                ],
                "technologies": [
                    "Monitoring, Verification and Accounting (MVA) technologies for carbon storage",
                    "subsurface sensing",
                    "subsurface imaging",
                    "prototype field deployment"
                ],
                "markets": [
                    "fossil energy",
                    "carbon capture and storage (CCS)",
                    "geothermal energy",
                    "subsurface monitoring markets"
                ],
                "industry": [
                    "Energy",
                    "Geoscience",
                    "Environmental Monitoring"
                ],
                "key_contacts": [
                    "Lucas C Payne - Contract Specialist, 304-285-5220, lucas.payne@netl.doe.gov"
                ],
                "key_dates": [
                    "2016-03-07T17:58:06+00:00",
                    "2016-04-28T16:25:46+00:00",
                    "2016-05-05",
                    "2016-09-30"
                ],
                "grant_value": "Award range: $500,000 to $2,500,000 per award; Estimated total program funding: $9,000,000."
            },
            "date": "2016-03-07",
            "score": 0.45079711750736684,
            "source_uuid":"efc9689c-b321-400a-bf7a-361f73e718df",
            "source_name":"Grants.Gov"
        }
    ]
},
{
    "uuid":"8eab9c1c-4d7d-4f94-83b4-d6a3e203887a",
    "scores":{"total":0.76,"market":0.33,"competitive":0.31,"funding":0.44},
    "title": "Innovative Production And Separation Methodology For Copper-64 (cu-64)",
    "summary": "New method to optimize and standardize the production and separation of Cu-64, enhancing its availability and uniformity across different sites.",
    "references": [
        {
            "uuid":"",
            "title": "Process Scale-Up and Optimization/Efficiency Improvements for Rare Earth Elements (REE) and Critical Materials (CM) Recovery from United States Coal-Based Resources",
            "summary": {
                "summary": "DOE-NETL issued a Funding Opportunity Announcement to solicit applications for scale-up and optimization of rare earth element (REE) and critical materials (CM) extraction from U.S. coal-based resources, including novel and conventional approaches. The FOA defines two Areas of Interest (AOIs) covering bench-scale to pilot-scale production and efficiency improvements for REE/CM recovery, with cooperative agreements and cost-sharing. The program totals up to $20 million, with an award ceiling of $5 million per award, and closed in 2019 (archived).",
                "concise_summary": "DOE-NETL seeks applicants to develop/scale rare earth element and critical material extraction from U.S. coal resources; two AOIs; $20M total.",
                "products": [
                    "Recovery of rare earth elements and critical materials from U.S. coal-based resources",
                    "Bench-scale and pilot-scale extraction/separation processes for REEs/CMs",
                    "Scale-up methodologies and optimization of REE/CM recovery facilities",
                    "Two Areas of Interest addressing novel and conventional REE/CM production"
                ],
                "technologies": [
                    "Rare earth element and critical material extraction and separation from coal-based resources",
                    "Bench-scale to pilot-scale process scale-up",
                    "Optimization and efficiency improvements for REE/CM recovery facilities",
                    "Conventional and novel extraction/separation concepts"
                ],
                "markets": [
                    "U.S. energy and manufacturing sectors requiring REEs and CM supplies",
                    "Magnetics, electronics, catalysts, and related advanced materials sectors",
                    "Supply chain applications for critical materials derived from coal resources"
                ],
                "industry": [
                    "Energy",
                    "Mining and Mineral Processing",
                    "Materials Science",
                    "Electronics",
                    "Magnetics",
                    "Catalysts",
                    "Manufacturing"
                ],
                "key_contacts": [
                    "Nicholas J. Anderson \u2014 Contract Specialist, nicholas.anderson@netl.doe.gov, 412-386-5536"
                ],
                "key_dates": [
                    "2018-12-12T15:30:56+00:00",
                    "2019-06-10",
                    "2019-10-31"
                ],
                "grant_value": "Award ceiling: $5,000,000 per award; award floor: $1; estimated total program funding: $20,000,000"
            },
            "date": "2018-12-12",
            "score": 0.44975071993058374,
            "source_uuid":"efc9689c-b321-400a-bf7a-361f73e718df",
            "source_name":"Grants.Gov"
        },
        {
            "uuid":"",
            "title": "Research, Development and Training in Isotope Production",
            "summary":  {
                "summary": "DOE's Office of Nuclear Physics issued a grant opportunity for R&D and training in isotope production to develop novel methods for producing and separating isotopes for medicine, science, and security. It targeted education and training of personnel and anticipated 6 awards with awards between $500k and $1.5M, funded by roughly $3M total program funding. The opportunity is now archived, with close date April 18, 2011 and archive date July 23, 2011.",
                "concise_summary": "DOE program for isotope production R&D and training; seeks innovative methods to produce/separate isotopes; up to six grants, $0.5-1.5M each.",
                "products": [
                    "Stable isotopes",
                    "Radioactive isotopes",
                    "Innovative isotope production technologies",
                    "Isotope separation technologies",
                    "Education and training programs in isotope production"
                ],
                "technologies": [
                    "Alternative methods to produce and separate isotopes",
                    "Isotope production technologies",
                    "Isotope separation technologies",
                    "Purification and distribution methods for isotopes"
                ],
                "markets": [
                    "Medicine",
                    "Homeland security",
                    "Physical sciences",
                    "Biological sciences",
                    "Geological sciences",
                    "Industry"
                ],
                "industry": [
                    "Nuclear physics research",
                    "Medical isotopes",
                    "Pharmaceuticals",
                    "Academic and government research institutions",
                    "Industrial isotope production"
                ],
                "key_contacts": [
                    "Kerwin A. Lawrence, Grant Analyst, kerwin.lawrence@science.doe.gov, 301-903-9842",
                    "Dennis R. Phillips, Program Manager, dennis.phillips@science.doe.gov, 301-903-7866"
                ],
                "key_dates": [
                    "2011-01-24T21:40:47+00:00",
                    "2011-01-24",
                    "2011-04-18",
                    "2011-07-23"
                ],
                "grant_value": "Award ceiling: $1,500,000; Award floor: $500,000; Estimated total program funding: $3,000,000."
            },
            "date": "2011-01-24",
            "score": 0.42360024907379235,
            "source_uuid":"efc9689c-b321-400a-bf7a-361f73e718df",
            "source_name":"Grants.Gov"
        }
    ]
}
]

DETAILED_EXAMPLE= {
                    "executive_summary":"The Sha Index Advantage Suite and the Innovative Cu-64 Production Methodology represent high-impact solutions targeting critical gaps in the energy transition and nuclear medicine markets, respectively. The Sha Index is exceptionally well-positioned to capitalize on the emerging Gold hydrogen economy, directly aligning with the ARPA-E RFI on Geologic Hydrogen Resource Exploration (2024) and previous USGS Colorado Plateau CESU initiatives ($1M+) that prioritize remote sensing for subsurface characterization. By providing a specialized spectral index for hydrogen seepage, the suite addresses a high-value market need for cost-effective exploration tools. Similarly, the Cu-64 production methodology addresses the urgent demand for standardized medical isotopes, a priority highlighted by the DOE Office of Nuclear Physics ($3M program) for innovative isotope separation. While the Sha Index leverages a robust historical and current funding landscape in geoscience and energy, the Cu-64 invention taps into a specialized pharmaceutical supply chain where uniform availability is the primary barrier to commercial scale. Together, these inventions demonstrate strong commercial viability by addressing specific technical challenges identified in federal R&D roadmaps across the DOE and USGS",
                    "detials":RD
}

REPORTS = {}

REPORT_01_UUID = 'cf5799f7-43ca-40f5-ae13-81982f8afafd'
REPORT_01 = {
                "status":"complete",
                "org_uuid":"94c97924-f612-43e2-92fe-59f5d87d4d58",
                "analysis_uuid":ANALYIS_RESULTS_01_UUID,
                "report_type":"Executive",
                "report":EXECUTIVE_EXAMPLE
            }


REPORT_02_UUID = '21b2d7a9-80ec-4555-beae-96804ad0f5bd'
REPORT_02 = {
                "status":"complete",
                "org_uuid":"ad79b8cf-96ee-4f3c-b264-3919c5541d72",
                "analysis_uuid":ANALYIS_RESULTS_02_UUID,
                "report_type":"Detailed",
                "report":DETAILED_EXAMPLE
            }

REPORTS[REPORT_01_UUID]=REPORT_01
REPORTS[REPORT_02_UUID]=REPORT_02

# MOCK DB

MOCK_DB = {
    "orgs": ORGS,
    "portfolios": PORFOLIOS,  
    "records": RECORDS,     
    "reports": REPORTS,
    "analysis":ANALYSIS_RESULTS,
    "sources":DEMAND_SOURCES,
    "reporttypes":REPORT_TYPES    
}


if __name__ == "__main__":

    pass


#EOF
