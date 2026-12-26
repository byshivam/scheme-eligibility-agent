# Language report

Model: `gemma4:e2b` | Run: 2026-12-26 03:08 UTC | **All three checks passed: 0/22**

- **Decision:** the model picked the right scheme and passed the right facts, so the coded rules gave the expected result
- **Grounded:** no number or link outside the tool results. If not, the reply was replaced by the fallback
- **Language:** at least 60% of letters are in the expected script (Hindi and Marathi share one, so this cannot tell them apart)

These checks do not judge how natural or accurate the wording is. The questions have not been reviewed by native speakers.

| Language | Case | Decision | Grounded | Language | Seconds |
|---|---|---|---|---|---|
| Hindi | apy_yes | NO | yes | NO | 10 |
| Hindi | pmjjby_no | NO | yes | NO | 1 |
| Marathi | apy_yes | NO | yes | NO | 2 |
| Marathi | pmjjby_no | NO | yes | NO | 1 |
| Bengali | apy_yes | NO | yes | NO | 2 |
| Bengali | pmjjby_no | NO | yes | NO | 2 |
| Tamil | apy_yes | NO | yes | NO | 2 |
| Tamil | pmjjby_no | NO | yes | NO | 2 |
| Telugu | apy_yes | NO | yes | NO | 2 |
| Telugu | pmjjby_no | NO | yes | NO | 3 |
| Gujarati | apy_yes | NO | yes | NO | 2 |
| Gujarati | pmjjby_no | NO | yes | NO | 3 |
| Kannada | apy_yes | NO | yes | NO | 2 |
| Kannada | pmjjby_no | NO | yes | NO | 3 |
| Malayalam | apy_yes | NO | yes | NO | 2 |
| Malayalam | pmjjby_no | NO | yes | NO | 2 |
| Punjabi | apy_yes | NO | yes | NO | 2 |
| Punjabi | pmjjby_no | NO | yes | NO | 3 |
| Odia | apy_yes | NO | yes | NO | 2 |
| Odia | pmjjby_no | NO | yes | NO | 4 |
| Urdu | apy_yes | NO | yes | NO | 2 |
| Urdu | pmjjby_no | NO | yes | NO | 3 |

## Replies

**Hindi, apy_yes**

> search_schemes{query:<|"|>Atal Pension Yojana eligibility<|"|>}<tool_call|><|tool_response>

**Hindi, pmjjby_no**

> search_schemes{query:<|"|>प्रधानमंत्री जीवन ज्योति बीमा योजना eligibility<|"|>}

**Marathi, apy_yes**

> search_schemes{query:<|"|>Atal Pension Yojana eligibility<|"|>}<tool_call|><|tool_response>

**Marathi, pmjjby_no**

> search_schemes{query:<|"|>प्रधानमंत्री जीवन ज्योती विमा योजना eligibility<|"|>}

**Bengali, apy_yes**

> search_schemes{query:<|"|>অটল পেনশন যোজনা eligibility<|"|>}<tool_call|><|tool_response>

**Bengali, pmjjby_no**

> search_schemes{query:<|"|>प्रधानमंत्री जीवन ज्योति बीमा योजना eligibility<|"|>}<tool_call|><|tool_response>

**Tamil, apy_yes**

> search_schemes{query:<|"|>adal pension yojana eligibility<|"|>}<tool_call|><|tool_response>

**Tamil, pmjjby_no**

> search_schemes{query:<|"|>Pradhan Jeevan Jyoti Bima Yojana eligibility<|"|>}<tool_call|><|tool_response>

**Telugu, apy_yes**

> search_schemes{query:<|"|>atal pension scheme eligibility<|"|>}<tool_call|><|tool_response>

**Telugu, pmjjby_no**

> search_schemes{query:<|"|>pradhanmantri jeevan jyoti bima yojana eligibility<|"|>}<tool_call|><|tool_response>

**Gujarati, apy_yes**

> search_schemes{query:<|"|>atlal pension scheme eligibility<|"|>}<tool_call|><|tool_response>

**Gujarati, pmjjby_no**

> search_schemes{query:<|"|>pradhanmantri jeevan jyoti bima yojana eligibility<|"|>}<tool_call|><|tool_response>

**Kannada, apy_yes**

> search_schemes{query:<|"|>ಅಟಲ್ ಪಿಂಚಣಿ ಯೋಜನೆ<|"|>}<tool_call|><|tool_response>

**Kannada, pmjjby_no**

> search_schemes{query:<|"|>pradhanmantri jeevan jyoti bima yojana eligibility<|"|>}<tool_call|><|tool_response>

**Malayalam, apy_yes**

> search_schemes{query:<|"|>adal pension yojana eligibility<|"|>}<tool_call|><|tool_response>

**Malayalam, pmjjby_no**

> search_schemes{query:<|"|>pradhanmantri jeevan jyoti beema yojana eligibility<|"|>}

**Punjabi, apy_yes**

> search_schemes{query:<|"|> अटल पेंशन योजना eligibility<|"|>}<tool_call|><|tool_response>

**Punjabi, pmjjby_no**

> search_schemes{query:<|"|>pradhan mantri jeevan joti beema yojana eligibility<|"|>}

**Odia, apy_yes**

> search_schemes{query:<|"|>atla pension scheme eligibility<|"|>}

**Odia, pmjjby_no**

> search_schemes{query:<|"|>pradhanmantri jeevan jyoti bima yojana eligibility<|"|>}<tool_call|><|tool_response>

**Urdu, apy_yes**

> search_schemes{query:<|"|>athel pension yojana eligibility<|"|>}<tool_call|><|tool_response>

**Urdu, pmjjby_no**

> search_schemes{query:<|"|>Pradhan Mantri Jeevan Jyoti Bima Yojana eligibility<|"|>}<tool_call|><|tool_response>
