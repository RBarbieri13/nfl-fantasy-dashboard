# Comprehensive Draft Prep Data Structure
# This contains all the detailed content for the Fantasy Football Command Center

LEAGUE_SETTINGS = {
    "format": "12-Team Superflex PPR",
    "draft_position": 3,
    "scoring": "Full PPR",
    "lineup": {
        "QB": 1,
        "RB": 2, 
        "WR": 2,
        "TE": 1,
        "FLEX": 1,
        "SUPERFLEX": 1,
        "DEF": 1,
        "K": 1,
        "BENCH": 7
    },
    "team_name": "Don't beat me I'm disabled"
}

KEEPER_DATA = {
    "your_keepers": [
        {
            "player": "Jayden Daniels",
            "position": "QB",
            "nfl_team": "WAS",
            "round": 2,
            "overall_pick": 22,
            "adp": 15,
            "value_generated": 12
        },
        {
            "player": "Puka Nacua", 
            "position": "WR",
            "nfl_team": "LAR",
            "round": 6,
            "overall_pick": 70,
            "adp": 8,
            "value_generated": 67
        }
    ],
    "league_keepers": [
        {
            "team": "Danes Dazzling Dores",
            "keepers": [
                {"round": 5, "overall": 60, "player": "Trey McBride", "nfl_team": "ARI", "position": "TE"},
                {"round": 8, "overall": 96, "player": "Jaylen Warren", "nfl_team": "PIT", "position": "RB"}
            ]
        },
        {
            "team": "LadyA", 
            "keepers": [
                {"round": 8, "overall": 95, "player": "Baker Mayfield", "nfl_team": "TB", "position": "QB"},
                {"round": 10, "overall": 119, "player": "Jerry Jeudy", "nfl_team": "CLE", "position": "WR"}
            ]
        },
        {
            "team": "Ryan's Team",
            "keepers": [
                {"round": 5, "overall": 52, "player": "De'Von Achane", "nfl_team": "MIA", "position": "RB"},
                {"round": 10, "overall": 117, "player": "Justin Fields", "nfl_team": "NYJ", "position": "QB"}
            ]
        },
        {
            "team": "Rory's Red Rocket",
            "keepers": [
                {"round": 2, "overall": 20, "player": "Derrick Henry", "nfl_team": "BAL", "position": "RB"},
                {"round": 10, "overall": 116, "player": "Jameson Williams", "nfl_team": "DET", "position": "WR"}
            ]
        },
        {
            "team": "Cha Cha Wambo (Klemp)",
            "keepers": [
                {"round": 6, "overall": 67, "player": "George Pickens", "nfl_team": "DAL", "position": "WR"},
                {"round": 10, "overall": 115, "player": "Chase Brown", "nfl_team": "CIN", "position": "RB"}
            ]
        },
        {
            "team": "Andrew's Amazing Team",
            "keepers": [
                {"round": 5, "overall": 55, "player": "Jonathan Taylor", "nfl_team": "IND", "position": "RB"},
                {"round": 10, "overall": 114, "player": "Nico Collins", "nfl_team": "HOU", "position": "WR"}
            ]
        },
        {
            "team": "Rock Goronsky's Team",
            "keepers": [
                {"round": 1, "overall": 8, "player": "Ja'Marr Chase", "nfl_team": "CIN", "position": "WR"},
                {"round": 10, "overall": 113, "player": "J.J. McCarthy", "nfl_team": "MIN", "position": "QB"}
            ]
        },
        {
            "team": "PHILLYPHILLY",
            "keepers": [
                {"round": 9, "overall": 105, "player": "Drake Maye", "nfl_team": "NE", "position": "QB"},
                {"round": 10, "overall": 112, "player": "Chuba Hubbard", "nfl_team": "CAR", "position": "RB"}
            ]
        },
        {
            "team": "The Silver Bullets",
            "keepers": [
                {"round": 8, "overall": 87, "player": "Ladd McConkey", "nfl_team": "LAC", "position": "WR"},
                {"round": 9, "overall": 106, "player": "Brock Bowers", "nfl_team": "LV", "position": "TE"}
            ]
        },
        {
            "team": "C be on C Ma Pu",
            "keepers": [
                {"round": 6, "overall": 62, "player": "Tee Higgins", "nfl_team": "CIN", "position": "WR"},
                {"round": 10, "overall": 110, "player": "Bucky Irving", "nfl_team": "TB", "position": "RB"}
            ]
        },
        {
            "team": "Dongrey Blonga",
            "keepers": [
                {"round": 2, "overall": 24, "player": "Lamar Jackson", "nfl_team": "BAL", "position": "QB"},
                {"round": 8, "overall": 85, "player": "Jaxon Smith-Njigba", "nfl_team": "SEA", "position": "WR"}
            ]
        }
    ]
}

REMAINING_PICKS = [3, 27, 46, 51, 75, 94, 99, 118, 123, 142, 147, 166, 171, 190, 195]

ROUND_BY_ROUND_STRATEGY = {
    "round_1": {
        "pick": 3,
        "primary_strategy": "Anchor RB or Elite WR",
        "primary_targets": ["Bijan Robinson", "Ja'Marr Chase"],
        "backup_options": ["Jahmyr Gibbs", "CeeDee Lamb"],
        "rationale": "Secure foundational piece. RB scarcity favors early selection. WR depth allows flexibility."
    },
    "round_2": {
        "pick": 22,
        "status": "KEEPER - Jayden Daniels",
        "strategy_implication": "QB position solved, exploit TE/RB value pocket",
        "recommended_pivots": "Target premium TE or finish RB build",
        "key_insight": "Most managers drafting QB here - exploit positional advantage"
    },
    "round_3": {
        "pick": 27,
        "strategy": "Value Capture Round",
        "primary_targets": ["Nico Collins", "Kenneth Walker III", "Mark Andrews"],
        "rationale": "Expert/public ADP gaps largest in this range. Don't reach for need."
    },
    "round_4": {
        "pick": 46,
        "strategy": "TE Value Window",
        "targets": ["Mark Andrews", "Trey McBride", "Sam LaPorta"],
        "rationale": "TE scarcity begins Round 5. Exploit early if value presents."
    },
    "round_5": {
        "pick": 51,
        "strategy": "Stack Building + Handcuffs",
        "targets": ["McLaurin/Ertz (Daniels stack)", "handcuffs for RBs"],
        "rationale": "Correlation upside while securing insurance policies"
    },
    "round_6": {
        "pick": 70,
        "status": "KEEPER - Puka Nacua",
        "strategy_implication": "Elite WR1 locked, enables flexible build",
        "value_generated": "Equivalent to drafting 8th overall pick"
    }
}

VALUES_AND_SLEEPERS = {
    "tier_1_foundational": [
        {
            "player": "Joe Burrow",
            "position": "QB",
            "nfl_team": "CIN",
            "adp_rank": 35,
            "projected_rank": 15,
            "voa_score": 20,
            "tier": 1,
            "rationale": "Post-Hype: Elite QB1 available at a QB2 price due to 2024 injury. Tied to an elite offense.",
            "source": "Fitz"
        },
        {
            "player": "Breece Hall",
            "position": "RB", 
            "nfl_team": "NYJ",
            "adp_rank": 36,
            "projected_rank": 25,
            "voa_score": 11,
            "tier": 1,
            "rationale": "Post-Hype: Top-5 talent whose ADP is suppressed by a poor 2024 team environment.",
            "source": "Fitz"
        },
        {
            "player": "Chase Brown",
            "position": "RB",
            "nfl_team": "CIN", 
            "adp_rank": 22,
            "projected_rank": 16,
            "voa_score": 6,
            "tier": 1,
            "rationale": "Beneficiary of Change: Poised for a true workhorse role after elite usage down the stretch in 2024.",
            "source": "Erickson"
        },
        {
            "player": "Jaxon Smith-Njigba",
            "position": "WR",
            "nfl_team": "SEA",
            "adp_rank": 31,
            "projected_rank": 24,
            "voa_score": 7,
            "tier": 1,
            "rationale": "Post-Hype: Undisputed WR1 with 100+ catch potential being drafted as a WR2.",
            "source": "Fitz"
        }
    ],
    "tier_2_calculated_gambles": [
        {
            "player": "Justin Fields",
            "position": "QB",
            "nfl_team": "NYJ",
            "adp_rank": 60,
            "projected_rank": 30,
            "voa_score": 30,
            "tier": 2,
            "rationale": "Konami Code: Elite rushing floor provides a top-10 QB ceiling at a massive ADP discount.",
            "source": "Erickson"
        },
        {
            "player": "Drake Maye",
            "position": "QB",
            "nfl_team": "NE",
            "adp_rank": 55,
            "projected_rank": 35,
            "voa_score": 20,
            "tier": 2,
            "rationale": "Konami Code: High-end rushing upside in an improved offense makes him a prime late-round QB target.",
            "source": "Fitz"
        },
        {
            "player": "James Conner",
            "position": "RB",
            "nfl_team": "ARI",
            "adp_rank": 47,
            "projected_rank": 34,
            "voa_score": 13,
            "tier": 2,
            "rationale": "Perennial Producer: Consistently delivers RB1 PPG numbers but is discounted due to age.",
            "source": "Erickson"
        }
    ],
    "tier_3_elite_handcuffs": [
        {
            "player": "Jordan Mason",
            "position": "RB",
            "nfl_team": "MIN",
            "adp_rank": 104,
            "projected_rank": 85,
            "voa_score": 19,
            "tier": 3,
            "rationale": "Handcuff-Plus: Projects for standalone Flex value with league-winning upside if Aaron Jones is injured.",
            "source": "Fitz"
        },
        {
            "player": "Zach Charbonnet", 
            "position": "RB",
            "nfl_team": "SEA",
            "adp_rank": 110,
            "projected_rank": 90,
            "voa_score": 20,
            "tier": 3,
            "rationale": "Elite Handcuff: Arguably the most valuable pure handcuff; proved he can handle a massive workload.",
            "source": "Erickson"
        }
    ]
}

PLATFORM_ADP_GAPS = {
    "espn_values": [
        {
            "player": "Kyren Williams",
            "position": "RB",
            "nfl_team": "LAR",
            "espn_adp": 32,
            "consensus_adp": 25,
            "gap": 7,
            "rationale": "Undervalued at ADP 32 (lowest of all platforms), despite projecting for one of the largest workloads in the league."
        },
        {
            "player": "DeVonta Smith",
            "position": "WR", 
            "nfl_team": "PHI",
            "espn_adp": 56,
            "consensus_adp": 42,
            "gap": 14,
            "rationale": "Absurdly low at ADP 56, making him a steal as a WR2/WR3."
        },
        {
            "player": "Jordan Mason",
            "position": "RB",
            "nfl_team": "MIN", 
            "espn_adp": 120,
            "yahoo_adp": 77,
            "gap": 43,
            "rationale": "Absurd value compared to Yahoo (77). ESPN offering late-round steal."
        }
    ],
    "yahoo_values": [
        {
            "player": "Puka Nacua",
            "position": "WR",
            "nfl_team": "LAR",
            "yahoo_adp": 15,
            "consensus_adp": 8,
            "gap": -7,
            "rationale": "Could prove to be a steal at ADP 15, though this price may not last."
        },
        {
            "player": "Patrick Mahomes",
            "position": "QB",
            "nfl_team": "KC",
            "yahoo_adp": 69,
            "consensus_adp": 55,
            "gap": 14,
            "rationale": "Lowest ADP at 69, making it viable to grab him a round early."
        }
    ],
    "sleeper_values": [
        {
            "player": "Jonathan Taylor",
            "position": "RB", 
            "nfl_team": "IND",
            "sleeper_adp": 23,
            "consensus_adp": 18,
            "gap": 5,
            "rationale": "Potential RB1 if healthy, available in late 2nd round."
        },
        {
            "player": "Tony Pollard",
            "position": "RB",
            "nfl_team": "TEN",
            "sleeper_adp": 76,
            "consensus_adp": 58,
            "gap": 18,
            "rationale": "Egregious ADP of 76, a high-volume RB with little competition."
        }
    ]
}

RISK_ASSESSMENT = {
    "high_risk_avoid": [
        {
            "player": "T.J. Hockenson",
            "position": "TE",
            "nfl_team": "MIN",
            "risk_level": "High",
            "issue": "ACL recovery timeline",
            "week_1_status": "Questionable",
            "fantasy_impact": "Reduced target share likely through Week 6. Addison benefits from slot usage.",
            "recommendation": "Avoid entirely"
        },
        {
            "player": "Rashee Rice",
            "position": "WR",
            "nfl_team": "KC",
            "risk_level": "High", 
            "issue": "6-8 week suspension likely",
            "week_1_status": "Active",
            "fantasy_impact": "Missing significant chunk of fantasy regular season.",
            "recommendation": "Fade at current 4th round ADP"
        },
        {
            "player": "Jayden Reed",
            "position": "WR",
            "nfl_team": "GB",
            "risk_level": "High",
            "issue": "Jones fracture in foot",
            "week_1_status": "Questionable", 
            "fantasy_impact": "High recurrence rate for this injury type.",
            "recommendation": "Downgrade significantly"
        }
    ],
    "medium_risk": [
        {
            "player": "Alvin Kamara",
            "position": "RB",
            "nfl_team": "NO",
            "risk_level": "Medium",
            "issue": "Extensive injury history",
            "fantasy_impact": "Statistically high probability of missing games.",
            "recommendation": "Handcuff required"
        },
        {
            "player": "Tyreek Hill",
            "position": "WR", 
            "nfl_team": "MIA",
            "risk_level": "Medium",
            "issue": "Age 30 + target competition",
            "fantasy_impact": "Declining target share with Waddle healthy.",
            "recommendation": "Monitor target trends"
        }
    ]
}

STACK_COMBINATIONS = {
    "recommended_stacks": [
        {
            "name": "Daniels + McLaurin + Ertz",
            "cost": "R2 (keeper) + R6 + R9",
            "upside": "Game script correlation maximizes ceiling weeks",
            "correlation_factor": 0.73,
            "type": "High Correlation"
        },
        {
            "name": "Purdy + Kittle",
            "cost": "R8 + R4",
            "upside": "49ers offense correlation with target vacuum",
            "correlation_factor": 0.71,
            "type": "QB-TE Stack"
        }
    ],
    "handcuff_priorities": [
        {
            "starter": "Saquon Barkley",
            "handcuff": "AJ Dillon",
            "priority": "Critical",
            "rationale": "Zero-cost insurance via undrafted add"
        },
        {
            "starter": "Aaron Jones",
            "handcuff": "Jordan Mason", 
            "priority": "High",
            "rationale": "Mason could emerge as lead back"
        }
    ]
}

OPPONENT_ANALYSIS = {
    "team_tendencies": [
        {
            "team": "LadyA",
            "pick": 1,
            "keepers": ["Baker Mayfield (R8)", "Jerry Jeudy (R10)"],
            "primary_need": "RB (critical)",
            "secondary_need": "WR depth", 
            "strategy": "Likely reaches for RB early, exploit WR value",
            "run_risk": "High for Bijan/Saquon/Henry"
        },
        {
            "team": "Dongrey Blonga",
            "pick": 2,
            "keepers": ["Lamar Jackson (R2)", "Jaxon Smith-Njigba (R8)"],
            "primary_need": "RB",
            "secondary_need": "WR",
            "strategy": "Set at QB, needs skill position depth",
            "run_risk": "Medium for RBs"
        },
        {
            "team": "PHILLYPHILLY", 
            "pick": 4,
            "keepers": ["Drake Maye (R9)", "Chuba Hubbard (R10)"],
            "primary_need": "Elite WR",
            "secondary_need": "RB depth",
            "strategy": "QB solved, likely targets WR early",
            "run_risk": "Low for RBs, medium for WRs"
        }
    ]
}

DEPTH_CHARTS = {
    "afc_east": {
        "buffalo_bills": {
            "QB": [
                {"name": "Josh Allen", "tier": "Elite", "notes": "Rushing floor + elite arm talent"}
            ],
            "RB": [
                {"name": "James Cook", "tier": "RB2", "notes": "High-powered offense benefits"},
                {"name": "Ray Davis", "tier": "Handcuff", "notes": "Goal line competition risk"}
            ],
            "WR": [
                {"name": "Keon Coleman", "tier": "WR3", "notes": "Josh Allen connection upside"},
                {"name": "Khalil Shakir", "tier": "WR3", "notes": "Slot safety blanket role"}
            ],
            "TE": [
                {"name": "Dalton Kincaid", "tier": "TE1", "notes": "High injury risk - avoid"}
            ]
        }
    },
    "afc_north": {
        "cincinnati_bengals": {
            "QB": [
                {"name": "Joe Burrow", "tier": "Elite", "notes": "Health when playing elite"}
            ],
            "RB": [
                {"name": "Chase Brown", "tier": "RB2", "notes": "Workhorse role locked in"}
            ],
            "WR": [
                {"name": "Ja'Marr Chase", "tier": "Elite", "notes": "WR1 overall ceiling"},
                {"name": "Tee Higgins", "tier": "WR1", "notes": "Contract situation uncertainty"},
                {"name": "Jermaine Burton", "tier": "WR5", "notes": "Sleeper behind elite duo"}
            ]
        },
        "baltimore_ravens": {
            "QB": [
                {"name": "Lamar Jackson", "tier": "Elite", "notes": "MVP ceiling dual-threat"}
            ],
            "RB": [
                {"name": "Derrick Henry", "tier": "RB1", "notes": "Age cliff risk at 31"},
                {"name": "Justice Hill", "tier": "Change of pace", "notes": "Passing down specialist"}
            ],
            "WR": [
                {"name": "Zay Flowers", "tier": "WR2", "notes": "Target share growth trajectory"}
            ],
            "TE": [
                {"name": "Mark Andrews", "tier": "TE1", "notes": "Expert favorite - 18 pick gap"},
                {"name": "Isaiah Likely", "tier": "TE2", "notes": "Threat to Andrews targets"}
            ]
        }
    }
}

NEWS_ALERTS = [
    {
        "date": "2025-08-30",
        "type": "injury",
        "player": "Tyjae Spears",
        "team": "TEN", 
        "headline": "Spears placed on IR with high-ankle sprain",
        "impact": "Massive value boost for Tony Pollard, who now projects for huge workload",
        "fantasy_impact": "High"
    },
    {
        "date": "2025-08-29",
        "type": "trade",
        "player": "Brian Robinson Jr",
        "team": "WAS",
        "headline": "Robinson traded to 49ers",
        "impact": "Jacory Croskey-Merritt surges in value to meaningful role",
        "fantasy_impact": "Medium"
    }
]