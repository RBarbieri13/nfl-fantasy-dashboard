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
            "yahoo_adp": 40,
            "consensus_adp": 35,
            "gap": 5,
            "rationale": "Small arbitrage window on Yahoo drafts."
        }
    ],
    "sleeper_values": [
        {
            "player": "Ricky Pearsall",
            "position": "WR",
            "nfl_team": "SF",
            "sleeper_adp": 88,
            "consensus_adp": 76,
            "gap": 12,
            "rationale": "Role stability suggests secure WR3 floor with upside."
        }
    ]
}

RISK_ASSESSMENT = {
    "high_risk_avoid": [
        {
            "player": "Anthony Richardson",
            "position": "QB",
            "nfl_team": "IND",
            "risk_level": "High",
            "issue": "Concussion and shoulder recurrence risk",
            "fantasy_impact": "High volatility; potential missed games",
            "recommendation": "Avoid at current ADP in non-best-ball formats"
        }
    ],
    "medium_risk": [
        {
            "player": "Raheem Mostert",
            "position": "RB",
            "nfl_team": "MIA",
            "risk_level": "Medium",
            "issue": "Age-related efficiency decline",
            "fantasy_impact": "Spike weeks, lower season-long durability",
            "recommendation": "Pair with contingency handcuff"
        }
    ]
}

STACK_COMBINATIONS = {
    "recommended_stacks": [
        {
            "name": "Daniels + McLaurin/Ertz (WAS)",
            "cost": "Mid rounds",
            "correlation_factor": "Medium",
            "type": "Team Stack",
            "upside": "Leverages rookie QB efficiency with concentrated target tree"
        },
        {
            "name": "Burrow + Chase + Bowers (CIN/LV)",
            "cost": "Premium",
            "correlation_factor": "High",
            "type": "Game Stack",
            "upside": "Elite ceiling in shootout environments"
        }
    ],
    "handcuff_priorities": [
        {
            "starter": "Aaron Jones",
            "handcuff": "Jordan Mason",
            "priority": "High",
            "rationale": "Clear three-down replacement scenario"
        }
    ]
}

OPPONENT_ANALYSIS = {
    "team_tendencies": [
        {
            "team": "Danes Dazzling Dores",
            "pick": 1,
            "keepers": ["Trey McBride", "Jaylen Warren"],
            "primary_need": "WR",
            "run_risk": "Medium",
            "strategy": "Likely WR-heavy early due to TE keeper"
        }
    ]
}

DEPTH_CHARTS = {
    "afc_east": {
        "buffalo_bills": {
            "QB": [
                {"name": "Josh Allen", "tier": "Elite", "notes": "Dual-threat MVP candidate"}
            ],
            "RB": [
                {"name": "James Cook", "tier": "RB2", "notes": "Receiving upside"}
            ],
            "WR": [
                {"name": "Khalil Shakir", "tier": "WR3", "notes": "Slot role expanding"}
            ],
            "TE": [
                {"name": "Dalton Kincaid", "tier": "TE1", "notes": "Red-zone usage uptick"}
            ]
        }
    },
    "afc_north": {},
    "nfc_east": {},
    "nfc_west": {},
}

# Basic news/market movement alerts used by /api/draftprep/news and all-data
NEWS_ALERTS = [
    {
        "timestamp": "2025-06-01T12:00:00Z",
        "headline": "Coaching scheme changes boost outside zone usage in SEA and MIN",
        "impact": "RB value up",
        "players": ["Kenneth Walker III", "Jordan Mason"],
        "notes": "Both teams expected to emphasize outside-zone; improves YAC profiles."
    },
    {
        "timestamp": "2025-06-02T09:30:00Z",
        "headline": "Patriots bolster WR room; rookie QB Maye early chemistry reports positive",
        "impact": "QB upside",
        "players": ["Drake Maye"],
        "notes": "Beat reports note designed rollout/RPO packages in camp."
    }
]

EXPERT_PICKS = {
    "erickson_must_haves": {
        "quarterbacks": [
            {
                "player": "Drake Maye",
                "team": "NE", 
                "rationale": "Elite arm talent with mobility. Improved weapons. Patriots investment suggests confidence. 18.1 fantasy points per game as rookie, QB15 pace.",
                "target_round": "Late rounds",
                "upside": "QB12-15 ceiling with rushing floor"
            },
            {
                "player": "Jordan Love",
                "team": "GB",
                "rationale": "Only QB with 5.5%+ passing TD rate last two seasons. Finished top-3 fantasy QB from Week 8-18 in 2023. ADP plummeted to QB18.",
                "target_round": "Mid rounds",
                "upside": "MVP conversation candidate, 25-1 odds"
            },
            {
                "player": "Justin Fields", 
                "team": "NYJ",
                "rationale": "Averaged 22 PPG from Week 4 onward in 2023. QB6 overall in 6 starts in 2024. Fourth in fantasy points per dropback (0.62).",
                "target_round": "Mid rounds",
                "upside": "Top-5 weekly ceiling with rushing ability"
            }
        ],
        "running_backs": [
            {
                "player": "Ashton Jeanty",
                "team": "LV",
                "rationale": "4,760 yards on 748 carries (6.4 YPA) with 50 TDs in college. Highest missed tackle forced per touch rate (39%). Clear path to lead NFL in touches.",
                "target_round": "Late Round 1/Early Round 2", 
                "upside": "Potential consensus 1.01 in 2026"
            },
            {
                "player": "Chase Brown",
                "team": "CIN",
                "rationale": "RB5 in PPG (18.4) and RB1 in expected PPG (22.3) after taking over in Week 9. Eight-game streak of 90+ scrimmage yards.",
                "target_round": "Round 2-3",
                "upside": "More explosive Kyren Williams with elite receiving role"
            },
            {
                "player": "Kenneth Walker",
                "team": "SEA", 
                "rationale": "PFF's 5th-highest graded RB with 61 forced missed tackles in 11 games. League-leading 30% forced missed tackle rate. Perfect for Kubiak offense.",
                "target_round": "Round 4",
                "upside": "True league winner in new-look Seahawks offense"
            },
            {
                "player": "Jordan Mason",
                "team": "MIN",
                "rationale": "Fourth in yards over expected per attempt. Second in total rushing yards (667) before Week 8 injury. One Aaron Jones injury away from full workload.",
                "target_round": "Late rounds",
                "upside": "League-winning upside if Jones gets injured"
            },
            {
                "player": "Braelon Allen",
                "team": "NYJ",
                "rationale": "Earned role as 20-year-old rookie. 91.7% conversion rate on 3rd-1 (best 2021-24). David Montgomery role in Jets offense.",
                "target_round": "Round 9-10", 
                "upside": "Role could grow exponentially with Fields RPO lanes"
            },
            {
                "player": "Kaleb Johnson",
                "team": "PIT",
                "rationale": "Led rookie class in dominator rating (33%). 1,500+ yards, 21 TDs, 6.4 YPC in 2024. Perfect Arthur Smith scheme fit.",
                "target_round": "Round 7",
                "upside": "Najee Harris replacement with 300 vacated touches"
            }
        ],
        "wide_receivers": [
            {
                "player": "Ladd McConkey",
                "team": "LAC",
                "rationale": "11th-best receiving grade via PFF with 100+ targets. Fourth overall with 2.59 yards per route run. Puka Nacua-lite skillset.",
                "target_round": "Early rounds",
                "upside": "Top-five wide receiver ceiling"
            },
            {
                "player": "Tetairoa McMillan", 
                "team": "CAR",
                "rationale": "6'5 matchup problem. Great route runner. College track record of massive volume. Bryce Young made strides late in 2024.",
                "target_round": "Round 4-5",
                "upside": "Clear alpha WR1 with size advantage"
            },
            {
                "player": "Jaylen Waddle",
                "team": "MIA",
                "rationale": "Lost yard per route run due to Jonnu Smith targets (now gone). Should return to force across middle of field with Tua healthy.",
                "target_round": "Round 6-7",
                "upside": "Top-20 wideout if ball gets back in air"
            },
            {
                "player": "Jauan Jennings",
                "team": "SF",
                "rationale": "Most underrated after breakout. Averaged 2.24 yards per route run (16th among WRs). Over 10 aDOT. Earned Purdy's trust.",
                "target_round": "Mid rounds",
                "upside": "No. 1 WR in 49ers offense potential"
            },
            {
                "player": "Josh Downs",
                "team": "IND",
                "rationale": "Dominance out of slot. Would have had 80+ catches, 1,000+ yards if healthy. Tops among Colts receivers in yards per route.",
                "target_round": "Round 6-8",
                "upside": "Jaxon Smith-Njigba-lite production"
            },
            {
                "player": "Keon Coleman",
                "team": "BUF",
                "rationale": "Prime second-year breakout. Averaged over 19 yards per catch. Could be this year's Jameson Williams with Josh Allen connection.",
                "target_round": "Round 7-8",
                "upside": "Top wideout spot in Buffalo"
            }
        ],
        "tight_ends": [
            {
                "player": "Travis Kelce",
                "team": "KC",
                "rationale": "97 balls last year but career-low 3 TDs. Most targeted TE in red zone. Positive touchdown regression due with Rice return.",
                "target_round": "Round 7-8",
                "upside": "Top-three tight end at half the cost"
            },
            {
                "player": "Evan Engram",
                "team": "DEN",
                "rationale": "Sean Payton will move him around and create opportunities. Could be Bo Nix's early favorite target. Force in red zone.",
                "target_round": "Round 8-9",
                "upside": "Top-five tight end ceiling"
            }
        ]
    },
    "fitz_analysis": {
        "sleepers": {
            "QB": ["Drake Maye", "J.J. McCarthy", "Michael Penix Jr."],
            "RB": ["Jordan Mason", "Zach Charbonnet", "Kyle Monangai", "Chris Rodriguez Jr."],
            "WR": ["Ricky Pearsall", "Keon Coleman", "Luther Burden", "Marvin Mims", "Jalen Coker"],
            "TE": ["Kyle Pitts", "Zach Ertz", "Brenton Strange"]
        },
        "busts": {
            "QB": ["Baker Mayfield", "Jared Goff", "C.J. Stroud"],
            "RB": ["James Cook", "David Montgomery", "Joe Mixon"],
            "WR": ["Tyreek Hill", "D.K. Metcalf", "Chris Godwin", "Brandon Aiyuk"],
            "TE": ["T.J. Hockenson", "Evan Engram", "Jonnu Smith"]
        },
        "early_round_values": ["Ashton Jeanty", "Drake London", "Brock Bowers", "Kenneth Walker", "George Kittle"],
        "middle_round_values": ["Tetairoa McMillan", "Calvin Ridley", "Aaron Jones", "Chris Olave"],
        "late_round_values": ["Drake Maye", "Keon Coleman", "Austin Ekeler", "Zach Ertz"]
    },
    "expert_consensus": {
        "agreed_targets": [
            {"player": "Ashton Jeanty", "rationale": "Workhorse potential"},
            {"player": "Chase Brown", "rationale": "Locked-in lead role"},
            {"player": "Kenneth Walker III", "rationale": "Scheme fit improvement"},
            {"player": "Tetairoa McMillan", "rationale": "Elite physical tools"}
        ],
        "agreed_fades": [
            {"player": "Baker Mayfield", "rationale": "TD regression incoming"},
            {"player": "T.J. Hockenson", "rationale": "Injury timeline concerns"},
            {"player": "Trey Benson", "rationale": "Crowded backfield usage"}
        ]
    }
}

POSITION_STRATEGY = {
    "quarterback": {
        "overview": "Quarterback is the most important position in football but not always in fantasy. In 1-QB leagues, you only need to start one, and the gap between high-level and mid-level fantasy quarterbacks isn't always that big. However, in Superflex leagues, quarterbacks are enormously important.",
        "when_to_draft": {
            "early_strategy": "Invest in top quarterbacks with needle-moving rushing stats. Josh Allen averages 24.2 fantasy points per game over last three years.",
            "late_strategy": "Wait until 8th round or later. Murray (ADP QB9) and Goff (QB10) available in 8th round provide solid production.",
            "opportunity_cost": "Key factor is opportunity cost. In 1QB league, you only start one QB but 5-6 RBs and WRs."
        },
        "tiers": {
            "tier_1_elite": {
                "players": ["Lamar Jackson", "Josh Allen", "Jayden Daniels", "Jalen Hurts", "Joe Burrow"],
                "analysis": "Lamar Jackson led all QBs with 25.6 fantasy points per game last season. Had career highs in passing yardage (4,172), TD passes (41), yards per attempt (8.8)."
            },
            "tier_2_solid": {
                "players": ["Patrick Mahomes", "Brock Purdy", "Drake Maye", "Baker Mayfield", "Bo Nix"],
                "analysis": "Brock Purdy averaging 8.9 yards per attempt for career. Tom Brady's best single-season YPA was 8.6 in 2011."
            },
            "tier_3_value": {
                "players": ["Jordan Love", "Dak Prescott", "Trevor Lawrence", "Justin Herbert", "J.J. McCarthy"],
                "analysis": "Dak Prescott was QB3 in fantasy scoring in 2023, averaging 20.7 fantasy points per game before injury."
            }
        },
        "key_insights": [
            "Mobile QBs provide higher ceiling and floor combination",
            "Rushing yards and TDs are premium fantasy scoring",
            "Late-round strategy viable in 1QB, risky in Superflex",
            "Target share and red zone looks drive consistency"
        ]
    },
    "running_back": {
        "overview": "Running back is usually a volatile, unpredictable position. The lack of RB weirdness made 2024 a weird year. Of the top 12 RBs by ADP, eight actually finished as RB1s.",
        "draft_approaches": {
            "zero_rb": "Bypass RBs in early rounds, focus on pass catchers. Viable because RB injuries create opportunities for backups.",
            "hero_rb": "Draft one top RB in first two rounds, then wait. Allows for heavy WR investment early.",
            "robust_rb": "RB-heavy approach - typically three RBs in first four rounds.",
            "opportunistic_rb": "Value-hunting approach. Jump on RB value when it presents itself."
        },
        "tiers": {
            "tier_1_elite": {
                "players": ["Bijan Robinson", "Saquon Barkley", "Jahmyr Gibbs", "Ashton Jeanty"],
                "analysis": "Saquon had 2,005 rushing yards and 15 total TDs. Gibbs scored league-high 20 TDs. Both have elite supporting casts."
            },
            "tier_2_rb1s": {
                "players": ["De'Von Achane", "Derrick Henry", "Christian McCaffrey", "Bucky Irving", "Josh Jacobs"],
                "analysis": "Henry entering age-31 season but seems indestructible. Had 1,921 rushing yards and 18 TDs with Ravens."
            },
            "tier_3_rb2s": {
                "players": ["Kenneth Walker III", "Breece Hall", "Alvin Kamara", "James Cook", "James Conner"],
                "analysis": "Walker perfect fit for new outside-zone scheme. Kamara still elite pass-catcher with 68 receptions despite age."
            }
        },
        "key_insights": [
            "Touch share and goal-line work drive ceiling",
            "Handcuffing suboptimal early, valuable late",
            "Age cliff real but varies by player",
            "Scheme fit increasingly important"
        ]
    },
    "wide_receiver": {
        "overview": "Wide receiver depth is a myth. Only 33 WRs played 10+ games and averaged double-digit points in half-PPR last season. The number of reliable point scorers is smaller than many think.",
        "league_settings_impact": {
            "2_wr_leagues": "Acceptable to keep pace with competitors, build advantages elsewhere",
            "3_wr_leagues": "Attack aggressively early. WRs make up 37.5% of starting lineup, 50% if you flex a WR"
        },
        "tiers": {
            "tier_1_elite": {
                "players": ["Ja'Marr Chase", "CeeDee Lamb", "Justin Jefferson"],
                "analysis": "Chase won Triple Crown: led NFL in catches (127), yards (1,708), TDs (17). Jefferson finished WR2 despite Sam Darnold."
            },
            "tier_2_wr1s": {
                "players": ["Malik Nabers", "Puka Nacua", "Brian Thomas Jr.", "Amon-Ra St. Brown", "Nico Collins"],
                "analysis": "Nabers had 109-1,204-7 in 15 games as rookie. Thomas thrived with 87-1,282-10 despite QB injuries."
            },
            "tier_3_wr2s": {
                "players": ["Tee Higgins", "Jaxon Smith-Njigba", "Davante Adams", "Garrett Wilson", "Tyreek Hill"],
                "analysis": "Smith-Njigba had impressive Year 2 breakout with 100-1,130-6. Wilson has three straight 1,000-yard seasons."
            }
        },
        "key_insights": [
            "Target share more predictive than talent",
            "Rookie WRs with early draft capital often pay off",
            "Slot receivers more consistent in PPR",
            "Red zone targets drive touchdown upside"
        ]
    },
    "tight_end": {
        "overview": "TE position has been rejuvenated. Rookies led all TEs in fantasy scoring last two years (LaPorta 2023, Bowers 2024). Now a buyer's market with solid value at various price points.",
        "draft_strategy": {
            "early_investment": "Spend up for Bowers, McBride, or Kittle if you want positional advantage",
            "middle_rounds": "Wait for LaPorta, Kelce, or Hockenson with solid value",
            "late_rounds": "Punt position, gamble on Kincaid, Pitts, or other bargains"
        },
        "tiers": {
            "tier_1_elite": {
                "players": ["Brock Bowers", "George Kittle", "Trey McBride"],
                "analysis": "Bowers finished 3rd among all pass catchers in receptions as 21-year-old rookie. Kittle cleared 1,000 yards again."
            },
            "tier_2_solid": {
                "players": ["Sam LaPorta", "Travis Kelce", "Mark Andrews", "T.J. Hockenson", "Evan Engram"],
                "analysis": "Kelce had 97 catches in age-35 season. Andrews scored 11 TDs from Week 6 on after slow start."
            },
            "tier_3_value": {
                "players": ["David Njoku", "Tucker Kraft", "Kyle Pitts", "Dallas Goedert"],
                "analysis": "Kraft turned in solid 50-707-7 season. Pitts only 24 with potential for breakout with new QB."
            }
        },
        "key_insights": [
            "Young TEs showing immediate impact",
            "Red zone usage drives scoring",
            "Injury risk higher than other positions", 
            "TE premium leagues change valuations significantly"
        ]
    }
}

# -------- Leagues (multi-league profile data) --------
LEAGUES = {
    "LOONGI": {
        "settings": LEAGUE_SETTINGS,
        "keepers": KEEPER_DATA,
        "remaining_picks": REMAINING_PICKS,
        "strategy": ROUND_BY_ROUND_STRATEGY,
        "draft_order": None,
    },
    "LOEG": {
        "settings": {
            "format": "10-Team 1QB PPR",
            "draft_position": 8,
            "scoring": "PPR",
            "lineup": {"QB": 1, "RB": 2, "WR": 2, "TE": 1, "FLEX": 2, "DEF": 1, "K": 1, "BENCH": 6},
            "team_name": "Don't beat me, I'm disabled"
        },
        "keepers": {"your_keepers": [], "league_keepers": []},
        "remaining_picks": [8, 13, 28, 33, 48, 53, 68, 73, 88, 93, 108, 113, 128, 133, 148],
        "strategy": {
            "round_1": {
                "pick": 8,
                "primary_strategy": "Anchor WR/RB (1QB)",
                "primary_targets": ["Amon-Ra St. Brown", "Ja'Marr Chase", "Bijan Robinson", "Saquon Barkley"],
                "backup_options": ["Jahmyr Gibbs", "CeeDee Lamb", "Breece Hall"],
                "rationale": "In 1QB PPR, prioritize elite WR or workhorse RB at 1.08. QB is de-emphasized."
            },
            "round_2": {
                "pick": 13,
                "strategy": "Pair the anchor: RB/WR value pocket",
                "primary_targets": ["Nico Collins", "Drake London", "Kenneth Walker III", "Josh Jacobs"],
                "rationale": "Round 2 snakes early; several Round 2 keeper locks reduce WR depth—be ready to take RB if WR tier is flat."
            },
            "round_3": {
                "pick": 28,
                "strategy": "Exploit TE value or best WR",
                "primary_targets": ["Mark Andrews", "Trey McBride", "Calvin Ridley", "Keon Coleman"],
                "rationale": "TE pocket often opens late R3/early R4. If TE misses, continue WR build."
            },
            "round_4": {
                "pick": 33,
                "strategy": "Balance and stacks",
                "primary_targets": ["Kenneth Walker III", "James Conner", "DeVonta Smith", "Jaylen Waddle"],
                "rationale": "Round 4 is a depth round. Consider soft stacks with your Round 1/2 picks when reasonable."
            },
            "round_5": {
                "pick": 48,
                "strategy": "Tier closures (WR/RB/TE)",
                "primary_targets": ["Trey McBride", "Brian Thomas Jr.", "Aaron Jones", "Tee Higgins"],
                "rationale": "With multiple R5 keepers on the board, be aggressive on the final names in a tier."
            },
            "round_6": {
                "pick": 53,
                "strategy": "Grab QB value (1QB) or continue WR/RB depth",
                "primary_targets": ["Dak Prescott", "Jordan Love", "David Njoku", "Zach Charbonnet"],
                "rationale": "1QB build: Wait for value QB in mid rounds; fine to keep loading WR/RB if board falls that way."
            }
        },
        "draft_order": {
            "year": 2025,
            "rounds": [
                {
                    "round": 1,
                    "picks": [
                        {"pick": 1, "team": "The Amen Cor..."},
                        {"pick": 2, "team": "BuffaLLLLLo ..."},
                        {"pick": 3, "team": "GranDolla"},
                        {"pick": 4, "team": "Collateral S..."},
                        {"pick": 5, "team": "Scott's Tots"},
                        {"pick": 6, "team": "MeMyGoateeAn..."},
                        {"pick": 7, "team": "The Sperm Th..."},
                        {"pick": 8, "team": "Arbitrary Ar..."},
                        {"pick": 9, "team": "The Smackdown"},
                        {"pick": 10, "team": "The Silver B..."}
                    ]
                },
                {
                    "round": 2,
                    "picks": [
                        {"pick": 1, "team": "The Sperm Th..."},
                        {"pick": 2, "team": "The Smackdown"},
                        {"pick": 3, "team": "Arbitrary Ar..."},
                        {"pick": 4, "team": "The Silver B...", "keeper": {"player": "Derrick Henry", "nfl_team": "BAL", "pos": "RB"}},
                        {"pick": 5, "team": "MeMyGoateeAn..."},
                        {"pick": 6, "team": "Scott's Tots"},
                        {"pick": 7, "team": "Collateral S...", "keeper": {"player": "Jahmyr Gibbs", "nfl_team": "DET", "pos": "RB"}},
                        {"pick": 8, "team": "GranDolla"},
                        {"pick": 9, "team": "BuffaLLLLLo ...", "keeper": {"player": "Ja'Marr Chase", "nfl_team": "CIN", "pos": "WR"}},
                        {"pick": 10, "team": "The Amen Cor..."}
                    ]
                },
                {
                    "round": 3,
                    "picks": [
                        {"pick": 1, "team": "The Amen Cor..."},
                        {"pick": 2, "team": "BuffaLLLLLo ..."},
                        {"pick": 3, "team": "GranDolla"},
                        {"pick": 4, "team": "Collateral S...", "keeper": {"player": "Nico Collins", "nfl_team": "HOU", "pos": "WR"}},
                        {"pick": 5, "team": "Scott's Tots"},
                        {"pick": 6, "team": "MeMyGoateeAn...", "keeper": {"player": "Jayden Daniels", "nfl_team": "WAS", "pos": "QB"}},
                        {"pick": 7, "team": "The Sperm Th..."},
                        {"pick": 8, "team": "Arbitrary Ar..."},
                        {"pick": 9, "team": "The Smackdown"},
                        {"pick": 10, "team": "The Silver B..."}
                    ]
                },
                {"round": 4, "picks": [
                    {"pick": 1, "team": "The Silver B..."},
                    {"pick": 2, "team": "The Smackdown"},
                    {"pick": 3, "team": "Arbitrary Ar..."},
                    {"pick": 4, "team": "The Sperm Th..."},
                    {"pick": 5, "team": "MeMyGoateeAn..."},
                    {"pick": 6, "team": "Scott's Tots"},
                    {"pick": 7, "team": "Collateral S..."},
                    {"pick": 8, "team": "GranDolla"},
                    {"pick": 9, "team": "BuffaLLLLLo ..."},
                    {"pick": 10, "team": "The Amen Cor..."}
                ]},
                {"round": 5, "picks": [
                    {"pick": 1, "team": "The Amen Cor..."},
                    {"pick": 2, "team": "BuffaLLLLLo ...", "keeper": {"player": "Kyren Williams", "nfl_team": "LAR", "pos": "RB"}},
                    {"pick": 3, "team": "GranDolla"},
                    {"pick": 4, "team": "Collateral S..."},
                    {"pick": 5, "team": "Scott's Tots", "keeper": {"player": "Malik Nabers", "nfl_team": "NYG", "pos": "WR"}},
                    {"pick": 6, "team": "MeMyGoateeAn..."},
                    {"pick": 7, "team": "The Silver B..."},
                    {"pick": 8, "team": "Arbitrary Ar...", "keeper": {"player": "Puka Nacua", "nfl_team": "LAR", "pos": "WR"}},
                    {"pick": 9, "team": "The Smackdown", "keeper": {"player": "Trey McBride", "nfl_team": "ARI", "pos": "TE"}},
                    {"pick": 10, "team": "The Sperm Th..."}
                ]},
                {"round": 6, "picks": [
                    {"pick": 1, "team": "The Silver B..."},
                    {"pick": 2, "team": "The Smackdown"},
                    {"pick": 3, "team": "Arbitrary Ar..."},
                    {"pick": 4, "team": "The Sperm Th..."},
                    {"pick": 5, "team": "MeMyGoateeAn..."},
                    {"pick": 6, "team": "Scott's Tots"},
                    {"pick": 7, "team": "Collateral S..."},
                    {"pick": 8, "team": "GranDolla"},
                    {"pick": 9, "team": "BuffaLLLLLo ..."},
                    {"pick": 10, "team": "The Amen Cor..."}
                ]},
                {"round": 7, "picks": [
                    {"pick": 1, "team": "The Amen Cor..."},
                    {"pick": 2, "team": "BuffaLLLLLo ..."},
                    {"pick": 3, "team": "GranDolla"},
                    {"pick": 4, "team": "Collateral S..."},
                    {"pick": 5, "team": "Scott's Tots"},
                    {"pick": 6, "team": "MeMyGoateeAn..."},
                    {"pick": 7, "team": "The Sperm Th..."},
                    {"pick": 8, "team": "Arbitrary Ar..."},
                    {"pick": 9, "team": "Arbitrary Ar..."},
                    {"pick": 10, "team": "The Silver B..."}
                ]},
                {"round": 8, "picks": [
                    {"pick": 1, "team": "The Silver B..."},
                    {"pick": 2, "team": "The Smackdown"},
                    {"pick": 3, "team": "Arbitrary Ar..."},
                    {"pick": 4, "team": "The Sperm Th..."},
                    {"pick": 5, "team": "MeMyGoateeAn..."},
                    {"pick": 6, "team": "Scott's Tots"},
                    {"pick": 7, "team": "Collateral S..."},
                    {"pick": 8, "team": "GranDolla"},
                    {"pick": 9, "team": "BuffaLLLLLo ..."},
                    {"pick": 10, "team": "The Amen Cor..."}
                ]},
                {"round": 9, "picks": [
                    {"pick": 1, "team": "The Amen Cor...", "keeper": {"player": "Bucky Irving", "nfl_team": "TB", "pos": "RB"}},
                    {"pick": 2, "team": "BuffaLLLLLo ..."},
                    {"pick": 3, "team": "GranDolla", "keeper": {"player": "Brian Thomas Jr.", "nfl_team": "JAX", "pos": "WR"}},
                    {"pick": 4, "team": "Collateral S..."},
                    {"pick": 5, "team": "Scott's Tots"},
                    {"pick": 6, "team": "MeMyGoateeAn..."},
                    {"pick": 7, "team": "The Silver B..."},
                    {"pick": 8, "team": "Arbitrary Ar..."},
                    {"pick": 9, "team": "The Smackdown"},
                    {"pick": 10, "team": "The Sperm Th...", "keeper": {"player": "Jaxon Smith-Njigba", "nfl_team": "SEA", "pos": "WR"}}
                ]},
                {"round": 10, "picks": [
                    {"pick": 1, "team": "The Sperm Th...", "keeper": {"player": "Bo Nix", "nfl_team": "DEN", "pos": "QB"}},
                    {"pick": 2, "team": "The Smackdown"},
                    {"pick": 3, "team": "Arbitrary Ar...", "keeper": {"player": "Bryce Young", "nfl_team": "CAR", "pos": "QB"}},
                    {"pick": 4, "team": "The Silver B...", "keeper": {"player": "Khalil Shakir", "nfl_team": "BUF", "pos": "WR"}},
                    {"pick": 5, "team": "MeMyGoateeAn...", "keeper": {"player": "Courtland Sutton", "nfl_team": "DEN", "pos": "WR"}},
                    {"pick": 6, "team": "Scott's Tots", "keeper": {"player": "Brock Bowers", "nfl_team": "LV", "pos": "TE"}},
                    {"pick": 7, "team": "Collateral S..."},
                    {"pick": 8, "team": "GranDolla", "keeper": {"player": "Justin Fields", "nfl_team": "NYJ", "pos": "QB"}},
                    {"pick": 9, "team": "BuffaLLLLLo ..."},
                    {"pick": 10, "team": "The Amen Cor...", "keeper": {"player": "Ladd McConkey", "nfl_team": "LAC", "pos": "WR"}}
                ]}
                # Rounds 11-15 follow same order as shared; entries without explicit keeper remain as team-only picks.
            ]
        }
    }
}