# clever-gordon-design-doc
Goal: I want to have a platform that allows me to ask deep questions of polling data when available, questions like
Are young people overwhelmingly voting for the Green Party?
Where is the Conservative polling fightback coming from?
Who is voting for Labour anymore
Sources: Ideally first hand sources like YouGov Data Tables/CSVs whoever is a member of the British Polling Council https://www.britishpollingcouncil.org/officers-members/
Grain: The canonical unit of analysis for this project is a poll, but most analytical facts exist at a poll-by-breakdown-by-party grain. So it'll have two, an Anchor Grain (poll_id) and then an Analytical Grain (pool_id/subgroup/party)
Entities: poll, question, breakdown, response option, sample
Non-Goals: weighting methods