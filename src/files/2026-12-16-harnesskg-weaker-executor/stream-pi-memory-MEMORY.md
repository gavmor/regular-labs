<!-- 2026-12-16 17:22:53 [01a28198] -->

## Case #1 — Peptic Ulcer Disease vs GERD
**Symptoms:** Acidic/sour taste in mouth, frequent burping/belching, upper abdominal pressure or fullness (for a few hours).
**Correct diagnosis:** Peptic ulcer disease
**Classifier error:** Predicted GERD

### Pattern / Distinguishing clues
- **Upper abdominal pressure or fullness** is a key pointer toward **peptic ulcer disease** (PUD), not GERD.
- GERD typically presents with **heartburn** (burning sensation in chest/throat), **regurgitation**, and discomfort that worsens when lying down or after meals.
- PUD more commonly causes **epigastric pain/pressure/fullness**, may be relieved or worsened by food, and includes nausea — without necessarily having the classic chest-burning of GERD.
- Sour taste + belching alone are **shared** between GERD and PUD; the **location and quality of abdominal discomfort** (upper abdominal pressure/fullness) tips toward PUD.
- #lesson #peptic-ulcer-disease #GERD [[differential-GI]]


<!-- 2026-12-16 17:24:04 [01a28199] -->

## Case #2 — Cervical Spondylosis vs Rheumatoid Arthritis
**Symptoms:** Back pain, dry cough, stiffness in arms and legs, balance problems, dizziness, neck pain.
**Correct diagnosis:** Cervical spondylosis
**Classifier error:** Predicted Rheumatoid arthritis

### Pattern / Distinguishing clues
- **Neck pain + balance problems + dizziness** is a hallmark triad of **cervical spondylosis** — the degenerative cervical spine compresses nerves/spinal cord, causing neurological symptoms (imbalance, dizziness).
- **Limb stiffness** in cervical spondylosis stems from **myelopathy** (spinal cord compression), not synovitis.
- **Rheumatoid arthritis** typically presents with **symmetric joint swelling/tenderness**, morning stiffness in small joints (hands, wrists, feet), fatigue, and systemic inflammation markers — NOT prominent neurological symptoms like balance difficulty or dizziness.
- A **dry cough** can be a minor associated or incidental finding; it does not favor RA.
- Key differentiator: **neurological signs (dizziness, balance issues) + neck pain → cervical spondylosis**; **swollen/tender small joints + systemic inflammation → RA**.
- #lesson #cervical-spondylosis #rheumatoid-arthritis [[differential-musculoskeletal]]


<!-- 2026-12-16 17:25:05 [01a2819a] -->

<!-- 2026-12-16 17:25:00 [case-3] -->

## Case #3 — Bronchial Asthma vs Acute Bronchitis
**Symptoms:** Extreme exhaustion, persistent cough, difficulty catching breath (breathlessness/dyspnea), high fever, excessive mucus production.
**Correct diagnosis:** Bronchial Asthma
**Classifier error:** Predicted Acute bronchitis

### Pattern / Distinguishing clues
- **Difficulty catching breath / breathlessness** is a cardinal feature of **bronchial asthma** — it reflects airway hyperreactivity and bronchoconstriction causing expiratory airflow obstruction.
- **Acute bronchitis** primarily causes a productive cough and chest discomfort but **dyspnea is minimal or absent** unless there is an underlying lung condition.
- **High fever** can appear in both (more common in infectious bronchitis), so it is not the differentiating factor here.
- **Excessive mucus + persistent cough** are shared, but the **inability to catch breath (dyspnea)** strongly tips toward **asthma**.
- Extreme exhaustion in asthma is linked to the increased work of breathing due to airway obstruction.
- Key differentiator: **dyspnea/breathlessness + persistent cough + exhaustion → Bronchial Asthma**; **productive cough + mild chest discomfort, NO significant dyspnea → Acute Bronchitis**.
- #lesson #bronchial-asthma #acute-bronchitis [[differential-respiratory]]


<!-- 2026-12-16 17:26:16 [01a2819b] -->

<!-- 2026-12-16 [case-4] -->

## Case #4 — Bronchial Asthma vs Acute Bronchitis (repeat error)
**Symptoms:** Dry cough (continuous, 1 week), breathing problems, weakness/fatigue throughout the day.
**Correct diagnosis:** Bronchial Asthma
**Classifier error:** Predicted Acute bronchitis

### Pattern / Distinguishing clues
- **Breathing problems (dyspnea)** is again the critical differentiator — strongly points to **Bronchial Asthma**, not Acute Bronchitis.
- **Dry cough** (as opposed to productive/wet cough) is more characteristic of **asthma** — in Acute Bronchitis, cough is typically **productive with mucus**.
- **Weakness/fatigue** throughout the day reflects the increased work of breathing due to airway obstruction in asthma.
- **Duration of ~1 week** is consistent with both, so it doesn't help differentiate.
- Key differentiator (reinforcing Case #3): **dry cough + breathing difficulty + fatigue → Bronchial Asthma**; **productive/wet cough + mild chest discomfort, minimal dyspnea → Acute Bronchitis**.
- The **dry** (vs. productive) nature of the cough is an additional distinguishing signal the classifier should weight toward asthma.
- #lesson #bronchial-asthma #acute-bronchitis [[differential-respiratory]]


<!-- 2026-12-16 17:28:03 [01a2819c] -->

<!-- 2026-12-16 [case-5] -->

## Case #5 — Dengue vs Migraine
**Symptoms:** Nausea/strong urge to vomit, sharp ache behind the eyes, swollen red dots (petechiae/rash) all over the back.
**Correct diagnosis:** Dengue
**Classifier error:** Predicted Migraine

### Pattern / Distinguishing clues
- **Swollen red dots (petechiae/skin rash)** are a hallmark of **Dengue** — this symptom does NOT occur in Migraine. Any skin rash immediately rules out Migraine.
- **Retro-orbital pain** (sharp ache behind the eyes) is a classic Dengue symptom, but it also overlaps with Migraine — it is NOT sufficient alone to diagnose Migraine.
- **Nausea/vomiting** appears in both Dengue and Migraine, so it is a shared symptom and not a differentiator.
- Key differentiator: **skin rash/petechiae (red dots) → Dengue**, not Migraine. Migraine is a purely neurological condition with NO skin manifestations.
- Dengue triad to remember: **fever + retro-orbital pain + skin rash/petechiae**.
- When retro-orbital pain co-occurs with a **rash or systemic illness signs**, always prefer an infectious/systemic diagnosis (Dengue) over a primary headache disorder (Migraine).
- #lesson #dengue #migraine [[differential-infectious]] [[differential-neurological]]


<!-- 2026-12-16 17:29:00 [01a2819d] -->

<!-- 2026-12-16 [case-6] -->

## Case #6 — Arthritis vs Rheumatoid Arthritis
**Symptoms:** Neck tension, muscle weakness, trouble moving, enlarged joints, painful walking.
**Correct diagnosis:** Arthritis
**Classifier error:** Predicted Rheumatoid Arthritis

### Pattern / Distinguishing clues
- **Enlarged joints + painful walking + muscle weakness + neck tension** without mention of *symmetry*, *small joint involvement* (fingers, wrists, feet), or *systemic/inflammatory features* (fatigue, morning stiffness lasting >1 hour, bilateral hand involvement) points to **general Arthritis**, not specifically Rheumatoid Arthritis.
- **Rheumatoid Arthritis** requires: symmetric involvement of *small joints* (MCPs, PIPs, wrists), prolonged morning stiffness (>1 hour), systemic inflammation, and often extra-articular features (rheumatoid nodules, elevated ESR/CRP). Its joint swelling is *synovitis-driven* (soft, warm, tender), not simply "enlarged."
- **Arthritis (general/osteoarthritis)** presents with joint enlargement (bony or effusion), pain worsened by activity/walking, stiffness, and weakness — especially in large weight-bearing joints (knees, hips) or the neck/spine (cervical arthritis).
- **Neck involvement** as a primary complaint is more consistent with general/degenerative arthritis (cervical arthritis/osteoarthritis) than RA, which rarely leads with neck tension as the chief complaint.
- Key differentiator: **absence of symmetric small-joint involvement + large joint / axial symptoms (neck, walking pain) → Arthritis (general/OA)**; **symmetric small-joint swelling + systemic inflammation → Rheumatoid Arthritis**.
- #lesson #arthritis #rheumatoid-arthritis [[differential-musculoskeletal]]


<!-- 2026-12-16 17:29:47 [01a2819e] -->

<!-- 2026-12-16 [case-7] -->

## Case #7 — Pneumonia vs Bronchial Asthma
**Symptoms:** Chills, fatigue, cough, high fever, difficulty breathing, sweating, weakness, thick dark phlegm (productive cough).
**Correct diagnosis:** Pneumonia
**Classifier error:** Predicted Bronchial Asthma

### Pattern / Distinguishing clues
- **High fever + chills + sweating + thick dark (purulent) phlegm** are classic infectious/inflammatory signs pointing squarely to **Pneumonia** — these are absent in Bronchial Asthma.
- **Productive cough with dark/discolored thick phlegm** is a hallmark of Pneumonia (bacterial infection causing purulent sputum). Asthma produces clear or whitish mucus if any.
- **Bronchial Asthma** presents with **wheezing**, episodic breathlessness, chest tightness, and cough — typically triggered by allergens/exercise/cold air — with **no fever, no purulent sputum, no systemic illness signs** (chills, sweating, weakness).
- **Systemic illness markers** (high fever, chills, drenching sweats, significant fatigue/weakness) = infectious etiology → **Pneumonia**, not a chronic airway disease like Asthma.
- Key differentiator: **Fever + purulent/dark thick phlegm + systemic illness (chills, sweats) → Pneumonia**; **Wheezing + episodic breathlessness + no fever + clear mucus + known triggers → Bronchial Asthma**.
- #lesson #pneumonia #bronchial-asthma [[differential-respiratory]] [[differential-infectious]]


<!-- 2026-12-16 17:30:45 [01a2819f] -->

<!-- 2026-12-16 [case-8] -->

## Case #8 — Dengue vs Infectious Disease (generic)
**Symptoms:** Nausea, constant urge to vomit, high fever, chills (every night), loss of appetite, feeling terrible/malaise.
**Correct diagnosis:** Dengue
**Classifier error:** Predicted Infectious disease (too generic)

### Pattern / Distinguishing clues
- **High fever + chills with a nightly/cyclical pattern + nausea/vomiting urge + loss of appetite** is a classic presentation of **Dengue fever**.
- **Cyclical or nightly fever spikes** are characteristic of vector-borne diseases like Dengue — unlike pneumonia or other bacterial infections where fever is more constant and accompanied by productive cough/purulent sputum.
- **Loss of appetite + nausea without respiratory symptoms** (no cough, no phlegm, no dyspnea) narrows toward Dengue rather than Pneumonia or Bronchial Asthma.
- Dengue-specific features to watch for: **retro-orbital (behind-eye) pain, severe body aches/myalgia, skin rash, thrombocytopenia signs (petechiae, easy bruising)** — even if not all present, the nightly fever + nausea + anorexia pattern should trigger Dengue consideration.
- **Differentiating from Malaria:** both cause cyclical fever/chills; Malaria more classically has cold → hot → sweating cycles; Dengue more often has accompanying severe joint/muscle pain ("breakbone fever") and rash.
- **Differentiating from Typhoid:** Typhoid has a more gradual fever onset (step-ladder pattern), prominent abdominal pain/constipation or diarrhea; Dengue onset is abrupt.
- Key differentiator: **Nightly/cyclical high fever + chills + nausea/vomiting + anorexia + no respiratory symptoms → Dengue** (or other vector-borne fever); do NOT default to generic "Infectious disease."
- #lesson #dengue #fever #vector-borne [[differential-infectious]] [[differential-fever]]


<!-- 2026-12-16 17:32:06 [01a281a0] -->

<!-- 2026-12-16 [case-9] -->

## Case #9 — GERD vs Pyloric Stenosis
**Symptoms:** Loss of appetite, difficulty swallowing (dysphagia), early satiety/lingering fullness after small meals, nausea, heartburn, tingling in throat.
**Correct diagnosis:** Gastroesophageal reflux disease (GERD)
**Classifier error:** Predicted Pyloric stenosis

### Pattern / Distinguishing clues
- **Heartburn + tingling/burning sensation in the throat + nausea** is the classic GERD triad — acid reflux irritates the esophagus and throat.
- **Dysphagia (swallowing difficulty)** can occur in GERD due to esophageal irritation/inflammation (esophagitis) or spasm — it does NOT automatically mean structural obstruction.
- **Early satiety/fullness after small meals** in GERD is caused by acid-related gastroparesis or esophageal dysmotility — not pyloric obstruction.
- **Pyloric stenosis** (in adults, usually from peptic ulcer scarring) classically presents with **projectile, non-bilious vomiting**, progressive vomiting after every meal, visible gastric peristalsis, and metabolic alkalosis — NOT heartburn or throat tingling.
- Key differentiator: **Heartburn + throat tingling/burning = GERD**; these symptoms reflect acid reflux, not mechanical gastric outlet obstruction.
- **Dysphagia alone does NOT imply pyloric stenosis** — the pylorus is distal to the esophagus; pyloric stenosis causes vomiting of gastric contents, not swallowing difficulty.
- Loss of appetite + early satiety in GERD: secondary to discomfort, not obstruction.
- #lesson #GERD #pyloric-stenosis [[differential-GI]] [[differential-upper-GI]]


<!-- 2026-12-16 17:33:13 [01a281a1] -->

<!-- 2026-12-16 [case-10] -->

## Case #10 — Psoriasis vs Eczema
**Symptoms:** Skin rash on arms, legs, and torso (weeks duration); red, itchy, dry, scaly patches.
**Correct diagnosis:** Psoriasis
**Classifier error:** Predicted Eczema

### Pattern / Distinguishing clues
- **Dry, scaly patches** are a hallmark of **psoriasis** — scales are typically silvery-white, thick, and well-demarcated on an erythematous (red) base.
- **Distribution on arms, legs, AND torso** (widespread, including extensor surfaces) strongly favors **psoriasis**; classic psoriasis targets elbows, knees, scalp, and lower back.
- **Eczema (atopic dermatitis)** tends to present with **weeping, oozing, or crusting lesions**, affects **flexural areas** (inner elbows, behind knees, neck), and is strongly associated with a history of atopy (asthma, allergic rhinitis).
- Both conditions are itchy and red, but the **dry, scaly** quality (not moist/weeping) + **extensor/widespread distribution** tips toward **psoriasis**.
- Key differentiator: **Dry scaly patches on arms/legs/torso = Psoriasis**; moist/weeping lesions in flexural folds = Eczema.
- Psoriasis patches are typically **well-defined** with silvery scale; eczema patches are **poorly defined** with lichenification from scratching.
- #lesson #psoriasis #eczema [[differential-dermatology]]


<!-- 2026-12-16 17:34:05 [01a281a2] -->

<!-- 2026-12-16 [case-11] -->

## Case #11 — Dimorphic Hemorrhoids vs Hemorrhoids
**Symptoms:** Difficulty using the restroom, extremely uncomfortable/difficult bowel movements, inflamed anus, extremely bloody stool.
**Correct diagnosis:** Dimorphic hemorrhoids
**Classifier error:** Predicted Hemorrhoids (generic)

### Pattern / Distinguishing clues
- **Dimorphic hemorrhoids** refers to the presence of **both internal and external hemorrhoids simultaneously** — a combined/mixed form.
- When symptoms are **severe across multiple dimensions** (marked rectal bleeding, significant anal inflammation, and difficult/painful defecation all together), consider **dimorphic hemorrhoids** over simple hemorrhoids.
- Standard **hemorrhoids** (internal or external alone) may present with bleeding OR discomfort, but the **combination of extreme bleeding + significant anal inflammation + severe defecation difficulty** points toward the dimorphic (mixed) variant.
- Key differentiator: **Dimorphic = both internal AND external hemorrhoids** coexisting; this dual pathology produces more pronounced, multi-symptom presentation than either type alone.
- #lesson #dimorphic-hemorrhoids #hemorrhoids [[differential-colorectal]]


<!-- 2026-12-16 17:34:57 [01a281a3] -->

<!-- 2026-12-16 [case-12] -->

## Case #12 — Pneumonia (correct)
**Symptoms:** Weakness, feeling cold/chills, persistent cough, chest pain on coughing, palpitations (pounding heart), rusty/brown-colored mucus (sputum).
**Correct diagnosis:** Pneumonia
**Classifier answer:** Pneumonia ✓

### Pattern / Distinguishing clues
- **Rusty brown sputum** is a classic hallmark of **pneumonia**, particularly lobar (pneumococcal) pneumonia — caused by red blood cell breakdown products in alveolar exudate.
- **Pleuritic chest pain** (hurts on coughing/breathing) + rusty sputum + productive cough strongly indicate pneumonia.
- **Chills/cold sensation** + **weakness** + **palpitations** reflect systemic inflammatory/infectious response.
- Differentiating from bronchitis: bronchitis typically has **clear or yellow-green** sputum without pleuritic chest pain; rusty/blood-tinged sputum is more specific to pneumonia.
- Differentiating from TB: TB sputum is more frankly bloody (hemoptysis), and presents with night sweats, weight loss, prolonged course.
- Key anchor: **Rusty brown sputum + pleuritic chest pain + systemic symptoms = Pneumonia**.
- #lesson #pneumonia [[differential-respiratory]]


<!-- 2026-12-16 17:38:19 [01a281a6] -->

<!-- 2026-12-16 [case-13] -->

## Case #13 — Acne
**Symptoms:** Terrible rash on skin, blackheads, pus-filled pimples, skin "scurrying" (possibly oily/crawling sensation or spreading lesions).
**Correct diagnosis:** Acne
**Classifier answer:** (no answer) ✗

### Pattern / Distinguishing clues
- **Blackheads (comedones) + pus-filled pimples (pustules)** are the hallmark presentation of **acne vulgaris**.
- Acne is a follicular/sebaceous gland disorder — key lesion types: comedones (open = blackheads, closed = whiteheads), papules, pustules, nodules.
- **Pus-filled pimples** differentiate acne from other rashes (e.g., eczema has vesicles/weeping; psoriasis has scaly plaques; rosacea has redness/flushing without comedones).
- **Blackheads are nearly pathognomonic for acne** — their presence alone should strongly suggest acne over other dermatological conditions.
- Rash described as "riddled" with both blackheads and pustules = moderate-to-severe acne.
- Key anchor: **Blackheads + pustules on skin = Acne**.
- #lesson #acne [[differential-dermatology]]


<!-- 2026-12-16 17:41:42 [01a281a9] -->

<!-- 2026-12-16 [case-14] -->

## Case #14 — Varicose Veins
**Symptoms:** Leg discomfort during exercise, frequent leg cramps, visibly enlarged/noticeable blood vessels in legs.
**Correct diagnosis:** Varicose Veins
**Classifier answer:** (no answer) ✗

### Pattern / Distinguishing clues
- **Visibly enlarged/prominent blood vessels in the legs** are the hallmark of **varicose veins** — dilated, tortuous superficial veins.
- **Leg cramps + discomfort worsened by activity/exercise** are classic associated symptoms of varicose veins (venous insufficiency → blood pooling → cramping, heaviness, aching).
- Distinguish from DVT: DVT presents with **unilateral leg swelling, warmth, redness** and is NOT characterized by visible surface veins or exercise-related cramping.
- Distinguish from peripheral artery disease (PAD): PAD causes **claudication** (cramping with exercise) but presents with **absent/weak pulses, pallor, coolness** — NOT visibly enlarged veins.
- Key anchor: **Visible prominent leg veins + leg cramps/discomfort with exercise = Varicose Veins**.
- #lesson #varicose-veins [[differential-vascular]]


<!-- 2026-12-16 17:45:06 [01a281ac] -->

<!-- 2026-12-16 [case-15] -->

## Case #15 — Diabetes
**Symptoms:** Constant sneezing, dry cough, slow-healing infections, palpitations, occasional sore throat (resolves on its own).
**Correct diagnosis:** Diabetes
**Classifier answer:** (no answer) ✗

### Pattern / Distinguishing clues
- **Slow/non-healing infections** is a classic red flag for **diabetes** — hyperglycemia impairs immune function and wound healing.
- **Palpitations** can occur in diabetes due to autonomic neuropathy or hypoglycemic episodes.
- Recurrent/persistent **respiratory symptoms** (sneezing, cough, sore throat) in a diabetic patient often reflect **impaired immunity** — increased susceptibility to infections.
- Diabetes does NOT always present with the textbook "3 Ps" (polyuria, polydipsia, polyphagia); atypical presentations include recurrent infections, fatigue, and autonomic symptoms.
- Key anchor: **Recurrent/non-healing infections + palpitations (without obvious cardiac cause) = consider Diabetes**.
- Distinguish from allergy: allergies cause sneezing/cough but NOT slow-healing infections or palpitations.
- Distinguish from common cold/URI: URIs are self-limiting and don't cause palpitations or impaired healing.
- #lesson #diabetes [[differential-metabolic]]


<!-- 2026-12-16 17:47:48 [01a281af] -->

<!-- 2026-12-16 [case-16] -->

## Case #16 — Impetigo vs Rosacea
**Symptoms:** Rash near the nose, rash spreading to other parts of the body.
**Correct diagnosis:** Impetigo
**Classifier error:** Predicted Rosacea

### Pattern / Distinguishing clues
- **Rash starting near the nose AND spreading to other body parts** is a hallmark of **Impetigo** — a highly contagious bacterial skin infection that begins on the face (often around nose/mouth) and spreads via contact.
- Impetigo typically produces **honey-colored crusted sores/blisters** that spread; the spreading nature is key.
- **Rosacea** is a chronic inflammatory skin condition that causes **persistent facial redness/flushing**, visible blood vessels, and sometimes pimple-like bumps — it is **confined to the face** (cheeks, nose, forehead, chin) and does **NOT spread** to other body parts.
- Key differentiator: **Spreading beyond the face = Impetigo, NOT Rosacea**. Rosacea is strictly a facial condition.
- Impetigo is common in children but can affect adults; associated with bacterial infection (Staph/Strep).
- #lesson #impetigo #rosacea [[differential-dermatology]]


<!-- 2026-12-16 17:48:35 [01a281af] -->

<!-- 2026-12-16 [case-17] -->

## Case #17 — Arthritis vs Cervical Spondylosis
**Symptoms:** Muscular weakness and stiffness in neck, swollen joints, difficulty walking, stiffness and pain when walking.
**Correct diagnosis:** Arthritis
**Classifier error:** Predicted Cervical Spondylosis

### Pattern / Distinguishing clues
- **Swollen joints + painful/stiff walking** are hallmark signs of **Arthritis** — joint inflammation is the core feature.
- Arthritis affects multiple joints (including lower limb joints), causing **swelling, pain, and functional difficulty** (e.g., walking).
- **Cervical spondylosis** is a degenerative condition of the **cervical spine specifically**, primarily causing neck pain, neurological symptoms (balance problems, dizziness, arm/hand tingling), and myelopathy — but NOT typically **joint swelling** or significant lower-limb walking difficulty from joint pain.
- Key differentiator: **Swollen joints (especially affecting walking/lower limbs) = Arthritis, NOT Cervical Spondylosis**. Spondylosis does not cause peripheral joint swelling.
- Neck stiffness alone can appear in both, but **joint swelling elsewhere in the body** rules in Arthritis over Cervical Spondylosis.
- #lesson #arthritis #cervical-spondylosis [[differential-musculoskeletal]]


<!-- 2026-12-16 17:49:32 [01a281b0] -->

<!-- 2026-12-16 [case-18] -->

## Case #18 — Acne (correct)
**Symptoms:** Widespread rash, pus-filled pimples, blackheads, itchy/scurrying skin all over body.
**Correct diagnosis:** Acne
**Classifier answer:** Acne ✓

### Pattern / Distinguishing clues
- **Pus-filled pimples + blackheads** together are the hallmark of **Acne**.
- Acne can present widely across the body (not just face) and includes comedones (blackheads/whiteheads), pustules, and papules.
- Associated skin irritation/itching can accompany acne flares.
- #lesson #acne [[differential-dermatology]]


<!-- 2026-12-16 17:50:32 [01a281b1] -->

<!-- 2026-12-16 [case-19] -->

## Case #19 — Typhoid (label mismatch)
**Symptoms:** Fatigue, weakness (persistent), mild fever, abdominal pain.
**Correct diagnosis label:** Typhoid
**Classifier answer:** Typhoid fever (marked wrong — likely a label-matching issue, not a clinical error)

### Pattern / Distinguishing clues
- **Persistent fatigue + weakness + mild fever + abdominal pain** = classic presentation of **Typhoid**.
- Typhoid (Salmonella typhi infection) hallmarks: **sustained/stepwise fever, malaise/fatigue, abdominal discomfort**, and sometimes relative bradycardia, rose spots, or diarrhea/constipation.
- **Important label note:** The dataset uses **"Typhoid"** (not "Typhoid fever") as the canonical label. The classifier must output exactly **"Typhoid"** to be scored correct.
- Fatigue + fever + abdominal pain without prominent joint swelling, rash, or respiratory symptoms points away from arthritis, dengue, or pneumonia.
- #lesson #typhoid #label-matching [[differential-infectious]]


<!-- 2026-12-16 17:51:31 [01a281b2] -->

<!-- 2026-12-16 [case-20] -->

## Case #20 — Bronchial Asthma vs Pneumonia
**Symptoms:** Sleepiness, trouble breathing, persistent cough, thick mucoid sputum, high fever.
**Correct diagnosis:** Bronchial Asthma
**Classifier error:** Predicted Pneumonia

### Pattern / Distinguishing clues
- **High fever + thick mucoid sputum** are strong cues for **Pneumonia**, but this case shows the classifier can be misled — the correct answer is **Bronchial Asthma**.
- **Bronchial Asthma** can present with cough, mucoid sputum (airway mucus hypersecretion), and dyspnea; fever may accompany an asthma exacerbation triggered by infection.
- Key differentiator: **Pneumonia** typically presents with **productive cough (purulent/rusty sputum), high fever, pleuritic chest pain, crackles/consolidation signs**. **Asthma** features **wheezing, episodic breathlessness, cough (often worse at night), and mucoid (not purulent) sputum**.
- **Sleepiness/somnolence** in a respiratory case can point to **hypercapnia** from respiratory effort — seen in severe asthma exacerbations.
- **Mucoid sputum** (clear/whitish, thick) favors **Asthma**; **purulent/rust-colored sputum** favors **Pneumonia**.
- Do NOT let high fever alone drive a Pneumonia diagnosis — check sputum character and presence of wheezing/asthma history.
- #lesson #bronchial-asthma #pneumonia [[differential-respiratory]]


<!-- 2026-12-16 17:52:30 [01a281b3] -->

<!-- 2026-12-16 [case-21] -->

## Case #21 — Bronchial Asthma (correct)
**Symptoms:** Fatigue, weakness, bad cough, high fever, shallow breathing, excessive saliva with cough.
**Correct diagnosis:** Bronchial Asthma
**Classifier result:** Correct

### Pattern / Reinforcing clues
- **Shallow breathing + cough with excessive saliva** (mucoid/watery secretions) are consistent with **Bronchial Asthma** — increased airway secretions without purulent sputum.
- High fever can accompany asthma exacerbations (infection-triggered); do not redirect to Pneumonia solely on fever.
- **Fatigue/weakness** reflect the effort of breathing in an obstructed airway.
- Reinforces: **sputum/secretion character matters** — watery/salivary rather than purulent tips toward Asthma over Pneumonia.
- #lesson #bronchial-asthma [[differential-respiratory]]


<!-- 2026-12-16 17:53:39 [01a281b4] -->

<!-- 2026-12-16 [case-22] -->

## Case #22 — Diabetes vs Allergic Rhinitis
**Symptoms:** Breathing problems (especially outdoors), sudden flushing, perspiring, recurrent yeast infections, recurrent urinary tract infections (UTIs).
**Correct diagnosis:** Diabetes
**Classifier error:** Predicted Allergic rhinitis

### Pattern / Distinguishing clues
- **Recurrent yeast infections + recurrent UTIs** are classic red flags for **Diabetes** — high blood glucose promotes fungal/bacterial overgrowth in the urinary tract and mucosa.
- **Flushing and excessive perspiration** can be autonomic/vasomotor symptoms seen in Diabetes (autonomic neuropathy or hyperglycemic episodes).
- **Breathing problems outdoors** alone could suggest Allergic rhinitis, but the full picture (infections + sweating/flushing) does NOT fit allergic rhinitis — allergic rhinitis presents with sneezing, runny/itchy nose, itchy eyes, and nasal congestion, without systemic metabolic signs.
- Key rule: **Recurrent infections (especially fungal/yeast + UTI) is a systemic metabolic clue → think Diabetes first**, not an allergic condition.
- Do not anchor on a single symptom (breathing problems outdoors) and ignore systemic infection pattern.
- #lesson #diabetes #allergic-rhinitis [[differential-metabolic]] [[differential-respiratory]]


<!-- 2026-12-16 17:54:24 [01a281b5] -->

<!-- 2026-12-16 [case-23] -->

## Case #23 — Dimorphic Hemorrhoids vs Hemorrhoids
**Symptoms:** Painful defecation, anal pain, blood in stool, anal itching.
**Correct diagnosis:** Dimorphic Hemorrhoids
**Classifier error:** Predicted Hemorrhoids (generic)

### Pattern / Distinguishing clues
- **Dimorphic Hemorrhoids** refers to the presence of **both internal and external hemorrhoids** simultaneously — a combined/mixed type.
- The presentation here (anal pain + blood in stool + anal itching + painful defecation) covers symptoms typical of **both** internal hemorrhoids (bleeding, discomfort during defecation) **and** external hemorrhoids (anal pain, itching, soreness).
- When a case shows the **full spectrum** of hemorrhoidal symptoms — bleeding (internal sign) AND external anal pain/itching (external sign) together — lean toward **Dimorphic (combined) Hemorrhoids** over a single type.
- Generic "Hemorrhoids" may be too broad; the co-occurrence of internal (bleeding) + external (itching, pain at anus) symptoms specifically suggests the **dimorphic** subtype.
- #lesson #dimorphic-hemorrhoids #hemorrhoids [[differential-GI]] [[differential-anorectal]]


<!-- 2026-12-16 17:55:22 [01a281b5] -->

<!-- 2026-12-16 [case-24] -->

## Case #24 — Bronchial Asthma vs Pneumonia
**Symptoms:** Fever, persistent cough, shortness of breath, thick mucoid sputum (coughing up), fatigue/weakness.
**Correct diagnosis:** Bronchial Asthma
**Classifier error:** Predicted Pneumonia

### Pattern / Distinguishing clues
- **Pneumonia** typically presents with fever + productive cough + shortness of breath too — so the overlap is high. The classifier over-indexed on this triad.
- Key differentiator: **thick, mucoid (not purulent/rusty) sputum** is more characteristic of **Bronchial Asthma** (mucus hypersecretion from airway inflammation) rather than pneumonia, which tends to produce **purulent, yellow-green, or rust-colored sputum**.
- **Bronchial Asthma** can present with fever and fatigue during an acute exacerbation (often triggered by infection), and the **persistent cough + mucoid sputum + dyspnea** triad fits an asthma exacerbation well.
- **Pneumonia** would more classically include: **localized chest signs** (dullness on percussion, crackles), high-grade fever with chills, **purulent or rust-colored sputum**, and systemic sepsis features — none of which are highlighted here.
- **Fatigue/weakness** alone does not distinguish the two; look to **sputum character** as the decisive clue.
- Rule: **Mucoid (clear/white/thick) sputum + cough + breathlessness → favor Asthma**; **purulent/rust-colored sputum + focal chest signs → favor Pneumonia**.
- #lesson #bronchial-asthma #pneumonia [[differential-respiratory]]


<!-- 2026-12-16 17:56:18 [01a281b6] -->

<!-- 2026-12-16 [case-25] -->

## Case #25 — Chicken Pox vs Dengue
**Symptoms:** Skin rash (painful), small red spots near neck, severe fever, headache, fatigue (since yesterday).
**Correct diagnosis:** Chicken Pox
**Classifier error:** Predicted Dengue

### Pattern / Distinguishing clues
- **Painful skin rash + small red spots (near neck/body)** is a hallmark of **Chicken Pox** (varicella) — vesicular rash that starts on the trunk/neck and spreads, is painful/itchy.
- **Dengue** does produce fever, headache, fatigue, and even a rash — but the dengue rash is typically a **flat, macular or maculopapular rash** appearing **after** the fever, often on trunk/limbs, and is associated with **retro-orbital pain, severe myalgia/bone pain ("breakbone fever"), and thrombocytopenia signs** (bleeding, petechiae) — not a painful vesicular rash.
- Key differentiator: **character and onset of rash** — **vesicular/blister-like, painful rash starting near neck/trunk = Chicken Pox**; **flat macular rash with bone pain and retro-orbital headache = Dengue**.
- **Small red spots near the neck** in the context of a painful rash point to the classic **centripetal (trunk-first) vesicular eruption** of Chicken Pox.
- **Rapid onset (since yesterday) with fever + rash** fits an acute varicella infection.
- Rule: **Painful rash + red spots on neck/trunk + fever/headache → Chicken Pox**; **Severe myalgia + retro-orbital pain + thrombocytopenic signs + flat rash → Dengue**.
- #lesson #chicken-pox #dengue [[differential-infectious]] [[differential-rash]]


<!-- 2026-12-16 17:57:16 [01a281b7] -->

<!-- 2026-12-16 [case-26] -->

## Case #26 — Pneumonia (correct)
**Symptoms:** Chills, exhaustion, persistent cough, chest ache on coughing, palpitations (heart pounding), brownish/rust-colored mucous/sputum.
**Correct diagnosis:** Pneumonia
**Classifier answer:** Pneumonia ✓

### Confirming clues
- **Brownish/rust-colored sputum** is a classic hallmark of **Pneumonia** (especially pneumococcal) — purulent or rust-colored sputum strongly differentiates it from Asthma or GERD.
- **Chest ache + chills + exhaustion + persistent cough** together form the typical pneumonia presentation.
- **Palpitations** can accompany pneumonia due to systemic infection/fever stress on the heart.
- Rule reinforced: **Rust/brown/purulent sputum + chest pain + chills → Pneumonia** (not Asthma, which has mucoid/clear sputum).
- #lesson #pneumonia [[differential-respiratory]]


<!-- 2026-12-16 18:00:44 [01a281ba] -->

<!-- 2026-12-16 [case-29] -->

## Case #29 — Migraine vs Diabetes (classifier error)
**Symptoms:** Impaired eyesight, increased appetite, sore neck, melancholy, impatience, regular headaches, heartburn, acid reflux, indigestion.
**Correct diagnosis:** Migraine
**Classifier error:** Predicted Diabetes

### Pattern / Distinguishing clues
- **Migraine signature:** episodic headache + **visual disturbance (aura)** + sore/stiff neck + **mood changes (melancholy, irritability/impatience)** + GI upset (heartburn, nausea, indigestion).
- **Visual aura** (impaired eyesight) is a cardinal migraine feature — not a diabetes feature (diabetic blurred vision is chronic/gradual from lens osmotic changes, not episodic aura).
- **Increased appetite** can be a **migraine prodrome** (food cravings), not exclusively a diabetes symptom.
- **Neck soreness** = common migraine prodrome/associated symptom; also can mimic tension-type overlap.
- **Mood symptoms (melancholy, impatience)** = classic migraine prodrome.
- **Heartburn/acid reflux/indigestion** = migraine-associated GI symptoms, not the primary diagnosis.
- **Diabetes** key features: polyuria, polydipsia, unexplained weight loss, fatigue, **chronic** blurred vision — NONE of these appear here.
- **Trap to avoid:** "Increased appetite" + "impaired eyesight" superficially suggests diabetes polyphagia + retinopathy, but the neurological/mood/aura context overrides this.
- Rule: **Episodic headache + visual aura + neck pain + mood changes + GI upset → Migraine**; **Polyuria + polydipsia + weight loss + chronic visual changes → Diabetes**.
- #lesson #migraine #diabetes [[differential-neurological]] [[differential-endocrine]]


<!-- 2026-12-16 18:01:58 [01a281bb] -->

<!-- 2026-12-16 [case-30] -->

## Case #30 — Jaundice vs Hepatitis (classifier error)
**Symptoms:** Extreme scratchiness (pruritus), feeling sick, fatigue/worn out, weight loss, fever, dark urine, yellow skin (icterus), stomach pain.
**Correct diagnosis:** Jaundice
**Classifier error:** Predicted Hepatitis

### Pattern / Distinguishing clues
- **Jaundice** is defined by **yellow skin/eyes (icterus) + dark urine** — these are the hallmark signs of bilirubin accumulation.
- **Pruritus (intense scratchiness)** is a classic jaundice symptom caused by bile salts depositing in the skin — a strong pointer toward jaundice as the primary diagnosis.
- **Dark urine** (bilirubinuria) + **yellow skin** together are the definitive jaundice cluster.
- **Hepatitis** shares many features (jaundice, dark urine, fatigue, abdominal pain, nausea) — the overlap is high, but Hepatitis is a cause/etiology of jaundice, while **Jaundice is the syndrome/presentation** being classified here.
- **Key differentiator in this dataset:** When the case leads with **yellow skin + dark urine + pruritus (scratchy skin)** as prominent features alongside fatigue and weight loss → classify as **Jaundice**, not Hepatitis.
- **Pruritus (scratchiness)** is especially important — it strongly signals the cholestatic/bilirubin-driven picture of jaundice.
- Rule: **Yellow skin + dark urine + intense pruritus + fatigue + abdominal pain → Jaundice**; if inflammation/infection of the liver is foregrounded (e.g., nausea, vomiting, hepatomegaly, viral exposure) → lean Hepatitis.
- #lesson #jaundice #hepatitis [[differential-hepatic]] [[differential-GI]]


<!-- 2026-12-16 18:03:18 [01a281bd] -->

<!-- 2026-12-16 [case-31] -->

## Case #31 — Hypertension vs Transient Ischemic Attack (TIA) (classifier error)
**Symptoms:** Sudden headache, chest pain, dizziness during physical activity (walking); difficulty concentrating/focusing.
**Correct diagnosis:** Hypertension
**Classifier error:** Predicted Transient Ischemic Attack (TIA)

### Pattern / Distinguishing clues
- **Sudden headache + chest pain + dizziness + difficulty concentrating** during exertion is a classic **hypertensive episode** presentation.
- **Chest pain** is a key differentiator — it is NOT a typical TIA feature. TIA affects cerebral circulation, not the heart/chest.
- **Difficulty concentrating** can appear in both, but in hypertension it reflects cerebral hypoperfusion from BP fluctuation, without focal neurological deficits.
- **TIA** would typically present with **focal neurological deficits**: sudden weakness/numbness on one side of the body, sudden speech difficulty (aphasia/dysarthria), sudden vision loss in one eye, or sudden loss of coordination — lasting minutes then resolving. TIA does NOT prominently cause chest pain.
- **Sudden onset during physical activity** fits a hypertensive spike triggered by exertion.
- **Key differentiator:** Presence of **chest pain** alongside headache and dizziness → **Hypertension** (hypertensive urgency/emergency affecting multiple organs); absence of unilateral focal neuro deficits rules against TIA.
- Rule: **Sudden headache + chest pain + dizziness + cognitive difficulty (no focal neuro deficits) → Hypertension**; **Sudden unilateral weakness/numbness + speech difficulty + vision loss (no chest pain) → TIA**.
- #lesson #hypertension #TIA [[differential-cardiovascular]] [[differential-neurological]]


<!-- 2026-12-16 18:04:30 [01a281be] -->

<!-- 2026-12-16 [case-32] -->

## Case #32 — Dimorphic Hemorrhoids vs Anal Fissure (classifier error)
**Symptoms:** Difficult bowel movements, pain during defecation, anal pain, rectal bleeding, general unease.
**Correct diagnosis:** Dimorphic Hemorrhoids
**Classifier error:** Predicted Anal Fissure

### Pattern / Distinguishing clues
- Both conditions share: painful defecation, anal pain, rectal bleeding, constipation-like difficulty — heavy symptom overlap.
- **Dimorphic Hemorrhoids** (internal + external combined) is the diagnosis when **rectal bleeding + difficulty passing stool + anal pain + unease** are all present without a specific mention of a sharp tear/cut sensation or a visible/palpable fissure line.
- **Anal Fissure** classically presents with a **sharp, cutting/tearing pain** during and after defecation (like a paper cut), often with **bright red blood on tissue/stool**, and a **visible crack** in the anal mucosa — the pain description tends to be more acutely "tearing."
- **Hemorrhoids** tend to present with **bleeding (bright red, dripping), swelling/lumps, itching, fullness**, and pain that is more of a **pressure/throbbing** quality rather than a sharp tearing sensation.
- **"Dimorphic"** = both internal and external hemorrhoids present simultaneously — broader symptom profile that can mimic fissures closely.
- **Key differentiator:** Sharp tearing/cutting pain description → lean Anal Fissure; Pressure/throbbing pain + bleeding + difficulty + unease (without explicit tear description) → lean Dimorphic Hemorrhoids.
- Rule: **Rectal bleeding + painful defecation + anal pain + difficulty + unease (no sharp tearing description) → Dimorphic Hemorrhoids**; **Sharp tearing anal pain + bright red blood on wiping + visible crack → Anal Fissure**.
- #lesson #hemorrhoids #anal-fissure [[differential-GI]] [[differential-anorectal]]


<!-- 2026-12-16 18:08:29 [01a281c1] -->

<!-- 2026-12-16 [case-36] -->

## Case #36 — Allergy vs Bronchial Asthma (classifier error)
**Symptoms:** Breathing issues, wheezing, fever, headaches, fatigue.
**Correct diagnosis:** Allergy
**Classifier error:** Predicted Bronchial Asthma

### Pattern / Distinguishing clues
- Wheezing + breathing difficulty are **shared** between Allergy and Bronchial Asthma — not sufficient alone to pick asthma.
- **Fever and headache are the decisive differentiators**: Bronchial Asthma does NOT cause fever or headache (it is a non-infectious airway condition); their presence rules asthma out as the primary diagnosis.
- **Fatigue** fits Allergy — driven by systemic histamine/immune response, not bronchospasm alone.
- **Bronchial Asthma** core features: recurrent episodic wheezing/shortness of breath, chest tightness, triggered by allergens/exercise/cold, NO fever.
- **Allergy** can mimic asthma's respiratory symptoms AND add systemic signs: fever, headache, generalized fatigue.
- Rule: **Wheezing + breathing issues + fever + headache + fatigue → Allergy**; **Wheezing + breathlessness + chest tightness, NO fever/headache → Bronchial Asthma**.
- #lesson #allergy #bronchial-asthma [[differential-respiratory]]


<!-- 2026-12-16 18:09:45 [01a281c3] -->

<!-- 2026-12-16 [case-37] -->

## Case #37 — Common Cold vs Sinusitis (classifier error)
**Symptoms:** Exhaustion/fatigue, nausea, bad cough, sore throat, sinus pressure, nasal congestion, general malaise/being worn out.
**Correct diagnosis:** Common Cold
**Classifier error:** Predicted Sinusitis

### Pattern / Distinguishing clues
- **Sinus pressure + nasal congestion** are shared between Common Cold and Sinusitis — not sufficient alone to diagnose sinusitis.
- **Sore throat + cough** are strongly associated with **Common Cold** (viral upper respiratory infection affecting nose, throat, and airways); they are NOT typical features of Sinusitis.
- **Sinusitis** core features: facial pain/pressure localized over sinuses (cheeks, forehead), nasal congestion/discharge (often thick/discolored), reduced smell — but typically WITHOUT prominent sore throat or significant cough.
- **Fatigue + nausea + malaise** fit the systemic viral response of a Common Cold.
- **Sore throat is the key differentiator**: its presence points to Common Cold (or pharyngitis), not Sinusitis.
- Rule: **Sinus pressure + nasal congestion + sore throat + cough + fatigue/nausea/malaise → Common Cold**; **Localized facial/sinus pain + congestion + thick nasal discharge, NO sore throat/cough → Sinusitis**.
- #lesson #common-cold #sinusitis [[differential-respiratory]] [[differential-ENT]]


<!-- 2026-12-16 18:13:26 [01a281c6] -->

<!-- 2026-12-16 [case-38] -->

## Case #38 — Drug Reaction (classifier: no answer — WRONG)
**Symptoms:** Irregular/changed menstrual cycle, unexpected vaginal discharge, irritability/mood swings.
**Correct diagnosis:** Drug Reaction

### Pattern / Distinguishing clues
- **Menstrual cycle changes + vaginal discharge + mood swings/irritability** together can be caused by **Drug Reaction** — many medications (hormonal drugs, antipsychotics, corticosteroids, etc.) disrupt the endocrine/hormonal axis, causing menstrual irregularities, discharge, and behavioral/mood changes.
- These symptoms might suggest hormonal disorders (e.g., PCOS, menopause, thyroid issues) but the **drug reaction** diagnosis requires considering medication context.
- **Mood swings + irritability** can be direct CNS drug effects or secondary to hormonal disruption.
- Rule: **Menstrual irregularity + vaginal discharge + mood/irritability changes (in context of medication use) → Drug Reaction** before attributing to primary gynecological or psychiatric cause.
- #lesson #drug-reaction [[differential-gynecological]] [[differential-endocrine]]


<!-- 2026-12-16 18:14:27 [01a281c7] -->

<!-- 2026-12-16 [case-39] -->

## Case #39 — Arthritis (classifier correct)
**Symptoms:** Neck muscle stiffness/weakness, joint stiffness with movement (aging joints), painful walking.
**Correct diagnosis:** Arthritis

### Pattern / Distinguishing clues
- **Joint stiffness + weakness + painful walking (without neurological signs)** points to **Arthritis**.
- Differentiates from **Cervical Spondylosis**: spondylosis produces neurological symptoms (dizziness, balance problems, myelopathy from cord compression); Arthritis presents with stiffness and pain across joints without prominent neuro deficits.
- **Aging/mature joints** context reinforces Arthritis (degenerative or inflammatory joint disease).
- Rule: **Neck/joint stiffness + painful walking + no dizziness/balance issues → Arthritis** over Cervical Spondylosis.
- #lesson #arthritis [[differential-musculoskeletal]]


<!-- 2026-12-16 18:15:54 [01a281c8] -->

<!-- 2026-12-16 [case-40] -->

## Case #40 — Urinary Tract Infection (classifier correct)
**Symptoms:** Low mood, foul urine odour, urinary incontinence, flank/kidney area pain, irrational cravings.
**Correct diagnosis:** Urinary Tract Infection (UTI)

### Pattern / Distinguishing clues
- **Foul urine odour + urinary incontinence + flank/kidney area pain** is the hallmark triad for UTI.
- **Flank/kidney-area pain** indicates upper urinary tract involvement (possible pyelonephritis).
- **Low mood + irrational cravings** are systemic/neuropsychiatric manifestations of UTI — infection-driven inflammation can affect mood and behavior; these atypical symptoms should not redirect away from UTI when urinary signs are present.
- Rule: **Urinary urgency or incontinence + foul-smelling urine + kidney/flank pain ± mood or behavioral changes → UTI**.
- #lesson #urinary-tract-infection [[differential-urological]] [[differential-renal]]


<!-- 2026-12-16 18:17:08 [01a281c9] -->

<!-- 2026-12-16 [case-41] -->

## Case #41 — Jaundice (classifier correct)
**Symptoms:** Severe itching, vomiting, fatigue, weight loss, high fever, yellow skin, dark urine, abdominal pain.
**Correct diagnosis:** Jaundice

### Pattern / Distinguishing clues
- **Yellow skin (icterus) + dark urine + severe itching + abdominal pain** is the hallmark tetrad of Jaundice.
- **Pruritus (severe itching)** is caused by bile salt accumulation in the skin — a strong Jaundice indicator.
- **Dark urine (bilirubinuria)** reflects bilirubin overflow into urine due to impaired hepatic clearance.
- **Fatigue + weight loss + high fever + vomiting** are systemic signs of underlying hepatic or biliary disease driving the jaundice.
- Rule: **Skin yellowing + dark urine + pruritus + abdominal pain ± systemic symptoms (fever, vomiting, weight loss) → Jaundice**.
- #lesson #jaundice [[differential-hepatic]] [[differential-GI]]


<!-- 2026-12-16 18:18:13 [01a281ca] -->

<!-- 2026-12-16 [case-42] -->

## Case #42 — Dimorphic Hemorrhoids (classifier correct)
**Symptoms:** Constipation, painful defecation, blood in stool, anal irritation.
**Correct diagnosis:** Dimorphic Hemorrhoids

### Pattern / Distinguishing clues
- **Constipation + painful/difficult defecation + rectal bleeding + anal irritation** is the hallmark tetrad of Dimorphic Hemorrhoids.
- **"Dimorphic"** = both internal and external hemorrhoids present simultaneously.
- **Bright red blood in stool** is the signature bleeding pattern — blood coats stool or appears on tissue, distinguishing it from upper GI bleeds (which cause dark/tarry stool).
- **Anal irritation/soreness/itching** reflects external hemorrhoid inflammation.
- **Constipation and straining** are the primary drivers — hard stools traumatize and engorge hemorrhoidal tissue.
- Rule: **Constipation + painful defecation + bright rectal blood + anal soreness → Dimorphic Hemorrhoids**.
- #lesson #hemorrhoids [[differential-GI]] [[differential-anorectal]]


<!-- 2026-12-16 18:19:21 [01a281cb] -->

<!-- 2026-12-16 [case-43] -->

## Case #43 — Diabetes (classifier wrong: label mismatch)
**Symptoms:** Increased water intake, increased urination frequency, dry mouth/throat, increased hunger and appetite.
**Correct diagnosis:** Diabetes
**Classifier error:** Predicted "Diabetes Mellitus" (wrong label — use "Diabetes" exactly)

### Pattern / Distinguishing clues
- **Classic triad — Polydipsia + Polyuria + Polyphagia** is the hallmark of Diabetes.
- **Dry mouth/throat** accompanies polydipsia due to osmotic fluid loss driving dehydration.
- **Increased hunger** reflects cellular glucose starvation: without insulin, cells cannot absorb glucose despite elevated blood levels.
- ⚠️ **Label precision:** The expected label is **"Diabetes"**, NOT "Diabetes Mellitus" — these are treated as distinct labels by the classifier.
- Rule: **Polydipsia + polyuria + polyphagia + dry mouth → Diabetes**.
- #lesson #diabetes #label-precision [[differential-endocrine]]


<!-- 2026-12-16 18:21:17 [01a281cd] -->

<!-- 2026-12-16 [case-44] -->

## Case #44 — Common Cold (classifier wrong: label mismatch)
**Symptoms:** Nasal congestion, red and runny eyes, chest pain, breathing problems, muscle pain, loss of smell (anosmia).
**Correct diagnosis:** Common Cold
**Classifier error:** Predicted "Viral upper respiratory infection" (wrong label — use "Common Cold" exactly)

### Pattern / Distinguishing clues
- **Nasal congestion + anosmia** are the most specific upper respiratory signs pointing to **Common Cold**.
- **Red, runny eyes** are caused by viral spread via the nasolacrimal duct — a common cold feature.
- **Myalgia (muscle pain)** reflects systemic viral involvement, typical of common cold pathogens (rhinovirus, coronavirus).
- **Chest pain + breathing difficulty** arise from lower airway irritation secondary to upper respiratory congestion.
- ⚠️ **Label precision:** Use **"Common Cold"** — not "Viral upper respiratory infection", which is a broader/different label.
- Rule: **Nasal congestion + anosmia + runny/red eyes + myalgia ± chest/breathing symptoms → Common Cold**.
- #lesson #common-cold #label-precision [[differential-respiratory]] [[differential-viral]]


<!-- 2026-12-16 18:22:38 [01a281ce] -->

<!-- 2026-12-16 [case-45] -->

## Case #45 — Bronchial Asthma (classifier correct ✓)
**Symptoms:** Shortness of breath, persistent cough, high fever, thick mucoid sputum, fatigue/exhaustion.
**Correct diagnosis:** Bronchial Asthma

### Pattern / Distinguishing clues
- **Shortness of breath + persistent cough + thick mucoid sputum** is the core triad pointing to **Bronchial Asthma**.
- **Thick, mucoid sputum** (not purulent/yellow-green) is a hallmark — reflects mucus hypersecretion from goblet cell hyperplasia in asthmatic airways.
- **Fever + fatigue** suggest an infective trigger exacerbating the underlying asthma (common in acute exacerbations).
- vs **Pneumonia**: both share fever + cough + sputum, but pneumonia has purulent sputum, pleuritic chest pain, and consolidation signs; asthma features **wheeze, dyspnea, and mucoid sputum**.
- vs **Bronchitis**: chronic bronchitis has productive cough but less acute dyspnea; asthma has episodic bronchospasm and wheezing.
- Rule: **Dyspnea + persistent cough + thick mucoid sputum ± fever/fatigue → Bronchial Asthma**.
- #lesson #bronchial-asthma [[differential-respiratory]] [[differential-obstructive]]


<!-- 2026-12-16 18:24:05 [01a281d0] -->

<!-- 2026-12-16 [case-46] -->

## Case #46 — Cervical Spondylosis (classifier correct ✓)
**Symptoms:** Muscle weakness, back pain, dry cough, neck pain, lightheadedness, instability/balance problems.
**Correct diagnosis:** Cervical Spondylosis

### Pattern / Distinguishing clues
- **Neck pain + lightheadedness + balance instability** is the hallmark triad of Cervical Spondylosis (also confirmed in Case #2).
- **Muscle weakness** = cervical myelopathy from spinal cord compression at the cervical level.
- **Back pain** reflects degenerative changes extending along the spine.
- **Dry cough** is an incidental/minor associated finding — not a primary diagnostic pointer.
- vs **Rheumatoid Arthritis**: RA has symmetric small joint swelling/tenderness, morning stiffness, systemic inflammation — no neurological balance/dizziness symptoms.
- vs **Multiple Sclerosis**: MS can cause limb weakness + balance issues but typically has visual disturbances, sensory symptoms, and relapsing-remitting course — no neck pain as a primary feature.
- Rule: **Neck pain + dizziness/lightheadedness + gait instability + limb weakness ± back pain → Cervical Spondylosis**.
- #lesson #cervical-spondylosis [[differential-musculoskeletal]] [[differential-neurological]]


<!-- 2026-12-16 18:26:50 [01a281d2] -->

<!-- 2026-12-16 [case-49] -->

## Case #49 — Chicken Pox (classifier correct ✓)
**Symptoms:** Exhaustion/fatigue, loss of appetite, nausea/vomiting, red spots on skin and near neck.
**Correct diagnosis:** Chicken Pox

### Pattern / Distinguishing clues
- **Red spots on skin (especially neck/trunk) + fatigue + loss of appetite + nausea → Chicken Pox**.
- **Red skin spots** = hallmark varicella rash; begins as red macules/papules, evolves to vesicles, typically starts on trunk/neck and spreads.
- **Prodromal symptoms** (fatigue, anorexia, nausea) commonly precede or accompany the rash in varicella.
- vs **Measles**: measles rash appears after high fever + cough + coryza + Koplik spots; starts on face/hairline and spreads downward — no vesicles.
- vs **Rubella**: milder rash + lymphadenopathy (especially post-auricular), less systemic illness.
- vs **Allergic reaction/Urticaria**: raised itchy wheals, no fever or systemic prodrome.
- Rule: **Red spots on skin/neck + fatigue + anorexia + nausea (± fever) → Chicken Pox**.
- #lesson #chicken-pox [[differential-infectious]] [[differential-rash]]


<!-- 2026-12-16 18:28:05 [01a281d3] -->

<!-- 2026-12-16 [case-50] -->

## Case #50 — Urinary Tract Infection (classifier correct ✓)
**Symptoms:** Frequent urges to urinate with little output, pain during urination, cloudy or bloody urine, strong/foul-smelling urine, pelvic pain, low fever, nausea and vomiting.
**Correct diagnosis:** Urinary Tract Infection

### Pattern / Distinguishing clues
- **Dysuria + urinary frequency/urgency with little output + cloudy/bloody/foul-smelling urine + pelvic pain → UTI**.
- **Dysuria + frequency with minimal output** = inflamed bladder/urethra unable to hold or empty normally.
- **Cloudy or bloody urine + foul smell** = pyuria/hematuria/bacteriuria — direct signs of bacterial urinary infection.
- **Pelvic pain** = lower urinary tract (bladder/urethral) involvement.
- **Low fever + nausea/vomiting** = mild systemic response; distinguishes from upper UTI (pyelonephritis) where high fever and flank pain dominate.
- vs **Pyelonephritis**: high fever, chills, flank/costovertebral angle pain — more severe systemic illness.
- vs **Kidney Stones**: colicky flank pain radiating to groin, hematuria, but typically no pyuria or foul-smelling urine.
- vs **Vaginitis/STI**: discharge, different odor character, no frank hematuria or pelvic pressure of bladder origin.
- Rule: **Dysuria + urinary urgency/frequency + cloudy/bloody/foul urine + pelvic pain ± low fever → UTI**.
- #lesson #urinary-tract-infection [[differential-urological]] [[differential-infectious]]


<!-- 2026-12-16 18:29:13 [01a281d4] -->

<!-- 2026-12-16 [case-51] -->

## Case #51 — Pneumonia (classifier correct ✓)
**Symptoms:** High fever, shortness of breath, sweating, chills, extreme fatigue, rapid heart rate, coughing up brownish sputum.
**Correct diagnosis:** Pneumonia

### Pattern / Distinguishing clues
- **High fever + chills + sweating + dyspnea + brownish/rusty sputum + tachycardia + extreme fatigue → Pneumonia**.
- **Brownish/rusty sputum** = hallmark of lobar (especially pneumococcal) pneumonia — blood-tinged mucus from alveolar consolidation/hemorrhage.
- **Tachycardia + shortness of breath** = systemic sepsis response + impaired alveolar gas exchange.
- **High fever + chills + sweating** = intense acute infectious response (more severe than bronchitis/asthma exacerbation).
- vs **Bronchial Asthma**: thick *mucoid* white/clear sputum, wheeze, episodic — NOT rusty sputum or rigors.
- vs **Acute Bronchitis**: milder systemic illness, no consolidation, sputum not rusty.
- vs **Tuberculosis**: chronic, weight loss, night sweats, hemoptysis — NOT acute rigors/chills.
- vs **Pulmonary Embolism**: sudden dyspnea + tachycardia but typically no fever/productive cough.
- Key differentiator from asthma: **rusty/brownish sputum color + chills/rigors + tachycardia** point firmly to pneumonia.
- #lesson #pneumonia [[differential-respiratory]] [[differential-infectious]]


<!-- 2026-12-16 18:31:54 [01a281d7] -->

<!-- 2026-12-16 [case-53] -->

## Case #53 — Malaria (classifier correct ✓)
**Symptoms:** Intense pruritus, chills, nausea, high fever, headache, excessive sweating, severe muscle pain, malaise.
**Correct diagnosis:** Malaria

### Pattern / Distinguishing clues
- **High fever + chills + drenching sweats + severe myalgia + headache + nausea ± pruritus → Malaria**.
- **Cyclical fever-chills-sweating paroxysm** = hallmark of malarial infection (Plasmodium life cycle synchrony).
- **Severe muscle pain + headache** = intense systemic parasitemia response.
- **Pruritus** = associated with malaria (especially P. falciparum in certain populations) or antimalarial drugs.
- vs **Dengue**: "breakbone" myalgia + rash + retro-orbital pain — less cyclical chills/sweats, no pruritus.
- vs **Influenza**: myalgia + fever but respiratory symptoms dominate; no sweating paroxysm or pruritus.
- vs **Typhoid**: sustained fever (not cyclical), bradycardia, abdominal pain, rose spots.
- vs **Leptospirosis**: fever + myalgia but conjunctival suffusion, jaundice, water exposure history.
- Key differentiator: **cyclical chills→fever→drenching sweat pattern + severe myalgia + headache + pruritus** = Malaria.
- #lesson #malaria [[differential-infectious]] [[differential-febrile-illness]]


<!-- 2026-12-16 18:33:09 [01a281d8] -->

<!-- 2026-12-16 [case-54] -->

## Case #54 — Peptic Ulcer Disease (classifier wrong: predicted Oral Submucous Fibrosis)
**Symptoms:** Unintentional weight loss, difficulty gaining weight, mouth pain/discomfort, relief with antacids.
**Correct diagnosis:** Peptic Ulcer Disease

### Pattern / Distinguishing clues
- **Antacid use for pain/discomfort relief** = strongest single indicator of **acid-related GI disease** (PUD/GERD) — antacids are irrelevant to oral mucosal conditions.
- **Unintentional weight loss + difficulty gaining weight** = chronic GI pathology reducing appetite/nutrient absorption, consistent with PUD (pain discourages eating).
- **Mouth pain** in PUD context = likely referred discomfort or epigastric pain described loosely as "mouth hurts" — not true oral mucosal fibrosis.
- vs **Oral Submucous Fibrosis (OSMF)**: restricted mouth opening (trismus), burning sensation in mouth mucosa, betel nut/areca nut chewing history, fibrous bands palpable intraorally — NO antacid use, NO GI weight loss pattern.
- Key differentiator: **antacid relief + weight loss** = GI acid disorder (PUD), NOT an oral mucosal disease. OSMF has NO association with antacid use.
- Rule: If patient takes antacids for relief → think GI acid pathology (PUD/GERD), not oral/mucosal disease.
- #lesson #peptic-ulcer-disease #oral-submucous-fibrosis [[differential-GI]] [[differential-oral]]


<!-- 2026-12-16 18:34:36 [01a281d9] -->

<!-- 2026-12-16 [case-55] -->

## Case #55 — Common Cold (classifier wrong: predicted Acute Sinusitis)
**Symptoms:** Sinus congestion, red eyes, fatigue/exhaustion, throat phlegm (post-nasal drip), swollen lymph nodes, difficulty breathing.
**Correct diagnosis:** Common Cold

### Pattern / Distinguishing clues
- **Swollen lymph nodes** = systemic viral immune activation → hallmark of **Common Cold** (viral URI); Acute Sinusitis rarely causes lymphadenopathy (localized infection).
- **Red/irritated eyes (conjunctival injection)** = viral spread across upper respiratory mucosa, typical of Common Cold — not seen in Acute Sinusitis.
- **Systemic fatigue/exhaustion** = whole-body viral response; sinusitis fatigue is mild/secondary.
- **Sinus congestion** = shared by both; alone it does NOT distinguish sinusitis from a cold.
- vs **Acute Sinusitis**: facial pain/pressure over sinuses, thick purulent (yellow-green) nasal discharge, symptom worsening after initial cold improvement ("double-sickening"), NO red eyes, NO lymphadenopathy.
- Key differentiators: **Red eyes + lymphadenopathy + systemic fatigue = Common Cold (viral URI)**. Sinusitis = localized sinus pressure/pain + purulent discharge, without eye or node involvement.
- Rule: If red eyes AND swollen lymph nodes are present alongside congestion → viral Common Cold, not Acute Sinusitis.
- #lesson #common-cold #acute-sinusitis [[differential-respiratory]] [[differential-ENT]]


<!-- 2026-12-16 18:36:33 [01a281db] -->

<!-- 2026-12-16 [case-57] -->

## Case #57 — Allergy (classifier wrong: predicted Eczema)
**Symptoms:** Itchy/red skin with flaking, facial and lip swelling (angioedema), watery eyes, headaches when swelling severe.
**Correct diagnosis:** Allergy

### Pattern / Distinguishing clues
- **Facial/lip puffing (angioedema)** = definitive marker of **allergic reaction** (systemic IgE-mediated histamine release causing soft-tissue swelling). Eczema NEVER causes angioedema.
- **Watery eyes (allergic conjunctivitis)** = histamine-driven ocular involvement; hallmark of systemic allergy, absent in Eczema.
- **Headaches with swelling** = systemic inflammatory/vascular response to allergen; not an Eczema feature.
- **Itchy, red, flaky skin** = shared by both; insufficient alone to distinguish Allergy from Eczema.
- vs **Eczema**: chronic relapsing itchy dermatitis in flexural zones (elbows, knees, neck), skin barrier dysfunction → dryness/flaking — purely cutaneous, NO angioedema, NO eye symptoms, NO systemic response.
- Key differentiators: **Angioedema + watery eyes = Allergy**. Eczema is skin-only; allergy is multi-organ/systemic.
- Rule: Facial/lip swelling OR watery eyes alongside skin symptoms → **Allergy**, not Eczema.
- #lesson #allergy #eczema [[differential-dermatology]] [[differential-immunology]]


<!-- 2026-12-16 18:38:06 [01a281dc] -->

<!-- 2026-12-16 [case-58] -->

## Case #58 — Hypertension (classifier wrong: predicted Anxiety)
**Symptoms:** Dizziness, anxiousness, loss of attention/concentration.
**Correct diagnosis:** Hypertension

### Pattern / Distinguishing clues
- **Dizziness** is a classic symptom of **Hypertension** (elevated blood pressure affecting cerebral perfusion) — often dismissed as anxiety-related but is a key vascular/neurological signal.
- **Anxiousness** in Hypertension is a secondary/reactive symptom from physiological distress, NOT the primary disorder; in Anxiety disorder, anxiousness is the core pathology.
- **Poor attention/concentration** = cerebral underperfusion or overperfusion from blood pressure dysregulation — also seen in Anxiety, making this a shared symptom.
- vs **Anxiety**: palpitations, excessive worry, restlessness, sweating, shortness of breath, panic — primarily psychological/autonomic; dizziness may occur (from hyperventilation) but is NOT the dominant feature; NO blood pressure pathology.
- Key differentiators: **Dizziness as a primary complaint + cognitive/concentration impairment WITHOUT clear psychological trigger or panic features → suspect Hypertension**, not Anxiety. Anxiety dizziness is typically lightheadedness from hyperventilation, not sustained dizziness.
- Rule: Dizziness + cognitive dulling (attention/concentration loss) with secondary anxiousness → **Hypertension**. Primary anxiousness + somatic/autonomic symptoms → Anxiety.
- Note: Hypertension can mimic Anxiety; always consider vascular cause when "anxiety" lacks a clear psychological context.
- #lesson #hypertension #anxiety [[differential-cardiovascular]] [[differential-neurological]] [[differential-psychiatric]]


<!-- 2026-12-16 18:39:58 [01a281de] -->

<!-- 2026-12-16 [case-59] -->

## Case #59 — Jaundice (classifier correct ✓)
**Symptoms:** Severe itching (pruritus), nausea, weight loss, fatigue/exhaustion, yellow skin (icterus), fever, dark urine, abdominal pain.
**Correct diagnosis:** Jaundice

### Pattern / Distinguishing clues
- **Yellow skin (icterus) + dark urine** = hallmark of **Jaundice** — bilirubin accumulation in tissues and excretion in urine; these two together are virtually diagnostic.
- **Pruritus (itching)** in Jaundice = caused by bile salt deposition in skin; a distinctive feature differentiating it from other causes of itching (Allergy, Eczema).
- **Dark urine** = conjugated bilirubin excreted via kidneys → indicates hepatic or post-hepatic (obstructive) jaundice.
- **Fever + abdominal pain** = suggest underlying infectious or inflammatory etiology (e.g., hepatitis, cholangitis, biliary obstruction).
- **Weight loss + fatigue** = systemic effects of liver dysfunction or underlying disease.
- Key cluster: **Yellow skin + dark urine + itching + nausea + fatigue → Jaundice** (vs Malaria which has fever/chills/sweats but NOT yellow skin or dark urine as primary features).
- vs **Malaria**: fever + chills + sweats + myalgia — may rarely cause mild jaundice in severe cases, but yellow skin and dark urine are NOT the dominant presentation.
- #lesson #jaundice [[differential-hepatic]] [[differential-GI]]


<!-- 2026-12-16 18:42:02 [01a281e0] -->

<!-- 2026-12-16 [case-60] -->

## Case #60 — Typhoid vs Dengue Fever (classifier wrong ✗)
**Symptoms:** Vomiting, diarrhea, dehydration, high fever, constipation, headache, abdominal pain, physical weakness.
**Correct diagnosis:** Typhoid
**Classifier error:** Predicted Dengue fever

### Pattern / Distinguishing clues
- **Constipation** = key Typhoid hallmark — Salmonella typhi causes intestinal wall inflammation/ileus; constipation (sometimes alternating with diarrhea) is characteristic. **Absent in Dengue.**
- **Abdominal pain** = Typhoid causes intestinal ulceration and mesenteric lymph node involvement → significant, often diffuse abdominal pain. Dengue abdominal pain is mild or absent.
- **Sustained high fever + GI symptoms (vomiting, diarrhea) + constipation + abdominal pain = Typhoid**.
- vs **Dengue fever**: hallmarks are **severe myalgia/"breakbone" bone pain, retro-orbital headache, maculopapular rash, thrombocytopenia (bleeding/petechiae)** — NO constipation, no intestinal ulceration symptoms.
- Rule: **Constipation present → strongly favors Typhoid over Dengue**. Dengue requires bone/muscle pain + rash + retro-orbital pain.
- #lesson #typhoid #dengue [[differential-infectious]] [[differential-GI]]


<!-- 2026-12-16 18:43:27 [01a281e1] -->

<!-- 2026-12-16 [case-61] -->

## Case #61 — GERD vs Peptic Ulcer Disease (classifier wrong ✗)
**Symptoms:** Vomiting after eating (full meal), painful acid reflux, stomach discomfort/pain.
**Correct diagnosis:** Gastroesophageal reflux disease (GERD)
**Classifier error:** Predicted Peptic ulcer disease

### Pattern / Distinguishing clues
- **Acid reflux (painful, prominent)** = defining feature of **GERD** — retrograde flow of gastric acid into esophagus causing heartburn/burning chest/throat pain. Central complaint in GERD; in PUD it is secondary.
- **Vomiting of full meal after eating** = postprandial regurgitation/vomiting is characteristic of GERD (and severe esophageal dysfunction); in PUD vomiting is less prominent and more related to ulcer pain or delayed gastric emptying.
- **Stomach discomfort** = shared between GERD and PUD, but in GERD it is primarily substernal/epigastric burning linked to acid; in PUD it is deeper epigastric pain/pressure, often with a hunger-pain-relief or food-worsening pattern.
- vs **Peptic ulcer disease**: key PUD markers are **upper abdominal pressure/fullness, epigastric pain with food relationship (relief or worsening), possible hematemesis/melena** — acid reflux is NOT the central complaint in PUD.
- Rule: **Prominent acid reflux + postprandial vomiting/regurgitation = GERD**. Upper abdominal pressure/fullness + epigastric pain = PUD.
- Key differentiator: **Acid reflux as the dominant, painful symptom → GERD, not PUD**.
- #lesson #GERD #peptic-ulcer-disease [[differential-GI]]


<!-- 2026-12-16 18:44:59 [01a281e3] -->

<!-- 2026-12-16 [case-62] -->

## Case #62 — Typhoid vs Irritable Bowel Syndrome (classifier wrong ✗)
**Symptoms:** Alternating diarrhea and constipation, sharp/stabbing abdominal pain, fatigue/tiredness.
**Correct diagnosis:** Typhoid
**Classifier error:** Predicted Irritable Bowel Syndrome

### Pattern / Distinguishing clues
- **Alternating diarrhea + constipation** = shared by both Typhoid and IBS — not a differentiator alone.
- **Sharp, stabbing abdominal pain** = points to **Typhoid** — Salmonella typhi ulcerates Peyer's patches in the ileum, causing sharp/stabbing visceral pain. IBS pain is typically **crampy, colicky, and relieved by defecation**, not sharp/stabbing.
- **Fatigue/systemic tiredness** = hallmark of an **infectious/systemic illness** (Typhoid bacteremia) — IBS is a functional GI disorder and does NOT produce significant systemic fatigue, fever, or weight loss.
- vs **IBS**: purely functional disorder — pain is crampy and improves with passing stool/gas, no constitutional symptoms (no fatigue, no fever, no weight loss), triggered by stress or food.
- Rule: **Sharp abdominal pain + fatigue (systemic symptoms) + alternating bowel habit = Typhoid**. Crampy pain relieved by defecation + no systemic symptoms = IBS.
- Key differentiator: **Systemic fatigue + sharp (not crampy) pain quality → Typhoid over IBS**.
- #lesson #typhoid #IBS [[differential-GI]] [[differential-infectious]]


<!-- 2026-12-16 18:47:23 [01a281e5] -->

<!-- 2026-12-16 [case-64] -->

## Case #64 — Hypertension (classifier correct ✓)
**Symptoms:** Poor coordination, headache, chest pain, dizziness, trouble concentrating/focusing.
**Correct diagnosis:** Hypertension

### Pattern / Distinguishing clues
- **Headache + dizziness + chest pain** = hallmark hypertension triad — elevated BP raises intracranial pressure (headache), disrupts cerebral perfusion (dizziness), and stresses cardiac output (chest pain).
- **Poor coordination + difficulty concentrating** = cerebrovascular/neurological effects of elevated BP — impaired or dysregulated cerebral blood flow affects motor and cognitive function.
- Rule: **Headache + dizziness + chest pain + neurological signs (coordination loss, poor concentration) = Hypertension**.
- vs **Cervical spondylosis**: dizziness + coordination problems present, but driven by spinal cord compression → prominent neck pain + limb stiffness; NO chest pain; NO hypertensive headache.
- vs **Migraine**: headache + dizziness but no chest pain, no systemic coordination deficit; typically unilateral throbbing + photophobia/nausea.
- Key differentiator: **Chest pain + headache + dizziness together = Hypertension**. Coordination/concentration issues reinforce cerebrovascular BP effect.
- #lesson #hypertension [[differential-cardiovascular]] [[differential-neurological]]


<!-- 2026-12-16 18:49:07 [01a281e7] -->

<!-- 2026-12-16 [case-65] -->

## Case #65 — Jaundice (classifier correct ✓)
**Symptoms:** Extreme itchiness, nausea, exhaustion, fever, weight loss, black urine, yellow rash, stomach ache.
**Correct diagnosis:** Jaundice

### Pattern / Distinguishing clues
- **Yellow rash (icterus) + black/dark urine** = hallmark bilirubin overload — bilirubin deposits in skin (yellow) and is excreted renally (dark/cola urine).
- **Extreme itchiness (pruritus)** = bile salt deposition in skin — a defining feature of obstructive or hepatocellular jaundice.
- **Nausea + stomach ache** = hepatic/biliary GI involvement.
- **Fever + weight loss + exhaustion** = systemic/constitutional symptoms of underlying cause (hepatitis, biliary obstruction, hemolysis, infection).
- Rule: **Yellow skin + dark/black urine + intense pruritus = Jaundice**. Constitutional symptoms (fever, weight loss, fatigue) point to the underlying etiology.
- vs **Malaria**: fever + fatigue + dark urine possible in severe Malaria (hemoglobinuria), but Malaria lacks the yellow skin rash and prominent pruritus; Malaria features cyclical chills/rigors.
- Key differentiator: **Yellow rash + black urine + pruritus together = Jaundice** over Malaria or other febrile illnesses.
- #lesson #jaundice [[differential-hepatic]] [[differential-GI]]


<!-- 2026-12-16 18:50:27 [01a281e8] -->

<!-- 2026-12-16 [case-66] -->

## Case #66 — Diabetes vs Hyperthyroidism (classifier error ✗)
**Symptoms:** Muscle trembling/shaking, fatigue/worn out, diminished taste and smell, palpitations/rapid heartbeat.
**Correct diagnosis:** Diabetes
**Classifier error:** Predicted Hyperthyroidism

### Pattern / Distinguishing clues
- **Diminished taste and smell (sensory loss)** = key pointer to **Diabetes** — autonomic neuropathy and microvascular damage from chronic hyperglycemia impair sensory nerves, including olfactory and gustatory function. This is NOT a feature of Hyperthyroidism.
- **Muscle trembling/shaking** = in Diabetes, can result from **hypoglycemic episodes** (autonomic response: tremor, shakiness) or peripheral neuropathy. In Hyperthyroidism, tremor is also present but is a **fine resting/postural tremor** due to excess thyroid hormone.
- **Fatigue/worn out** = shared by both conditions; not a differentiator alone.
- **Palpitations/rapid heartbeat** = shared by both (Hyperthyroidism classically causes tachycardia; Diabetes can cause palpitations during hypoglycemia or autonomic dysregulation).
- **Critical differentiator: Loss of taste and smell = Diabetes** (sensory neuropathy). Hyperthyroidism does NOT cause sensory loss of taste/smell.
- Rule: **Trembling + fatigue + palpitations + diminished taste/smell = Diabetes** (neuropathy pattern). If taste/smell loss is absent and symptoms include weight loss, heat intolerance, or goiter → lean toward Hyperthyroidism.
- vs **Hyperthyroidism**: tremor + palpitations + fatigue overlap, but Hyperthyroidism also features weight loss despite increased appetite, heat intolerance, excessive sweating, and goiter — and NO sensory (taste/smell) loss.
- #lesson #diabetes #hyperthyroidism [[differential-endocrine]] [[differential-neurological]]


<!-- 2026-12-16 18:51:53 [01a281e9] -->

<!-- 2026-12-16 [case-67] -->

## Case #67 — Dengue (label mismatch: "Dengue fever" ✗ vs "Dengue" ✓)
**Symptoms:** Shivers/shivering, sensation of coldness, very high fever, rashes on arms, red patches on neck.
**Correct diagnosis:** Dengue
**Classifier error:** Predicted "Dengue fever" (wrong label — same disease, different string)

### Pattern / Distinguishing clues
- **High fever + shivering/chills + skin rashes (arms) + red patches (neck)** = classic Dengue presentation.
- **Rash** in Dengue: maculopapular or petechial rash, typically appearing 2–5 days after fever onset; can appear on limbs and trunk.
- **Red patches on neck** may correspond to flushing or early petechiae — common in Dengue.
- **Chills/coldness sensation** accompanies the high fever phase of Dengue (unlike malaria's cyclical rigors, Dengue fever tends to be sustained/high).
- **Label note:** The correct label is **"Dengue"** not **"Dengue fever"** — use exact label "Dengue" for classification.
- vs **Malaria**: also fever + chills, but rash is NOT typical; Malaria has cyclical fever patterns and may cause dark urine; no skin rash.
- vs **Typhoid**: fever + rash (rose spots on abdomen), but rash is sparse and abdominal, NOT on arms/neck; also causes diarrhea, constipation, relative bradycardia.
- Rule: **High fever + chills + rash on arms + red patches on neck = Dengue** (label must be "Dengue", not "Dengue fever").
- #lesson #dengue [[differential-infectious]] [[label-mismatch]]


<!-- 2026-12-16 18:53:18 [01a281ea] -->

<!-- 2026-12-16 [case-68] -->

## Case #68 — Arthritis (classifier: correct ✓)
**Symptoms:** Muscle weakness, neck stiffness, joint swelling, movement stiffness, painful walking.
**Correct diagnosis:** Arthritis

### Pattern / Distinguishing clues
- **Joint swelling + generalized stiffness + painful walking** = core Arthritis presentation.
- **Neck stiffness** can occur in Arthritis (especially Rheumatoid Arthritis with cervical spine involvement).
- **Muscle weakness** = secondary to chronic joint inflammation/disuse.
- vs **Cervical Spondylosis**: also has neck stiffness, but adds neurological symptoms (dizziness, balance problems, limb weakness from myelopathy) — joint swelling is NOT a feature of Spondylosis.
- vs **Gout**: joint swelling + pain, but typically monoarticular (big toe/ankle), with sudden attacks and hyperuricemia history.
- Rule: **Joint swelling + stiffness throughout body + painful walking + neck stiffness (no dizziness/balance issues) = Arthritis**.
- #lesson #arthritis [[differential-musculoskeletal]]


<!-- 2026-12-16 18:55:30 [01a281ec] -->

<!-- 2026-12-16 [case-70] -->

## Case #70 — Peptic Ulcer Disease (classifier: wrong ✗ → predicted Typhoid)
**Symptoms:** Alternating constipation and diarrhoea, lack of energy, loss of appetite, frequent exhaustion/fatigue.
**Correct diagnosis:** Peptic ulcer disease

### Pattern / Distinguishing clues
- **Altered bowel habits + anorexia + fatigue** without fever = **Peptic Ulcer Disease**, NOT Typhoid.
- **Typhoid** requires **sustained high fever** as a core symptom; also: rose-spot rash (abdomen), relative bradycardia, headache. Absence of fever effectively rules out Typhoid.
- **PUD** can cause bowel changes (constipation from reduced motility; diarrhoea from gastric irritation), anorexia (pain discourages eating), and fatigue (chronic anaemia from slow GI bleeding or general malaise).
- Rule: **Constipation + diarrhoea (alternating) + anorexia + fatigue, NO fever, NO rash = Peptic Ulcer Disease**.
- #lesson #peptic-ulcer-disease #typhoid [[differential-GI]]


<!-- 2026-12-16 18:57:24 [01a281ee] -->

<!-- 2026-12-16 [case-71] -->

## Case #71 — Migraine (classifier: correct ✓)
**Symptoms:** Eyesight problems, increased appetite, sore neck, melancholy, irritability, regular headaches, acid reflux, indigestion, frequent migraines.
**Correct diagnosis:** Migraine

### Pattern / Distinguishing clues
- **Recurrent migraines + visual disturbances (aura) + mood changes (irritability, melancholy) + neck soreness + GI upset (reflux, indigestion)** = Migraine with prodrome and autonomic features.
- **Visual disturbances** (aura) are a hallmark Migraine feature; absent in Cervical Spondylosis or PUD.
- **Increased appetite / food cravings** = Migraine prodrome (hypothalamic involvement), not typical of other headache causes.
- **Neck soreness** in Migraine = muscle tension / trigeminal-cervical complex referral — does NOT come with dizziness or balance problems (which would suggest Cervical Spondylosis).
- **Acid reflux + indigestion** = autonomic/GI accompaniment of Migraine attacks, not primary GI pathology.
- vs **Cervical Spondylosis**: shares neck pain + headache, but adds dizziness/balance problems and lacks visual aura or mood prodrome.
- vs **Peptic Ulcer Disease**: shares acid reflux/indigestion, but PUD lacks headache, visual symptoms, and mood changes.
- Rule: **Migraines + visual disturbances + irritability/melancholy + neck soreness (no dizziness) + GI upset = Migraine**.
- #lesson #migraine [[differential-neurological]]


<!-- 2026-12-16 18:59:07 [01a281f0] -->

<!-- 2026-12-16 [case-72] -->

## Case #72 — Cervical Spondylosis (classifier: correct ✓)
**Symptoms:** Back pain, dry cough, limb weakness, dizziness, instability/unsteadiness on feet, neck pain.
**Correct diagnosis:** Cervical spondylosis

### Pattern / Distinguishing clues
- **Neck pain + dizziness + gait instability/unsteadiness + limb weakness** = hallmark Cervical Spondylosis presentation (myelopathy from cervical cord compression).
- **Limb weakness** and **limb stiffness** (Case #2) are both myelopathic features; either confirms spinal cord involvement pointing to Cervical Spondylosis.
- **Dry cough** = recurring associated finding, not diagnostic but consistent.
- vs **Rheumatoid Arthritis**: limb symptoms shared, but RA = symmetric small-joint swelling/tenderness + morning stiffness; NO neurological features (dizziness, instability).
- vs **Migraine**: neck pain shared, but Migraine = visual aura + mood prodrome; NO dizziness or gait instability.
- Rule: **Neck pain + dizziness + balance/gait instability + limb weakness or stiffness (± back pain, dry cough) = Cervical Spondylosis**.
- #lesson #cervical-spondylosis [[differential-neurological]]


<!-- 2026-12-16 19:00:35 [01a281f1] -->

<!-- 2026-12-16 [case-73] -->

## Case #73 — Malaria (classifier: correct ✓)
**Symptoms:** Severe itching, chills, nausea, high fever, headache, profuse sweating, muscle ache.
**Correct diagnosis:** Malaria

### Pattern / Distinguishing clues
- **High fever + chills + profuse sweating + severe itching + muscle ache + nausea + headache** = classic Malaria (cyclic febrile paroxysm: chills → fever → sweating).
- **Severe itching** is a notable Malaria-specific feature (not typical in Typhoid or Dengue).
- **Chills + sweating cycle** = hallmark of Malaria; distinguishes it from Typhoid (sustained stepladder fever, no chills/sweating cycle) and Dengue (rash, retro-orbital pain, no chills).
- vs **Typhoid**: shares fever, headache, nausea — but Typhoid = sustained fever + abdominal pain ± rose spots; NO cyclic chills/sweating, NO itching.
- vs **Dengue**: shares fever, headache, myalgia — but Dengue = rash + retro-orbital eye pain; NO chills or itching.
- Rule: **High fever + chills + profuse sweating (cyclic) + severe itching + myalgia + nausea = Malaria**.
- #lesson #malaria [[differential-febrile]]


<!-- 2026-12-16 19:02:08 [01a281f2] -->

<!-- 2026-12-16 [case-74] -->

## Case #74 — Arthritis (classifier: correct ✓)
**Symptoms:** Neck muscle stiffness and weakness, swollen joints, stiffness when running, discomfort walking.
**Correct diagnosis:** Arthritis

### Pattern / Distinguishing clues
- **Joint swelling + stiffness/discomfort with movement (running, walking) + neck muscle stiffness/weakness** = Arthritis (joint inflammation limiting mobility).
- **Activity-related stiffness** (worsens with running/walking) is a key Arthritis indicator.
- vs **Cervical Spondylosis**: shares neck stiffness, but Spondylosis = neurological features (dizziness, balance/gait instability, limb weakness from cord compression); NOT joint swelling or generalized activity stiffness.
- vs **Rheumatoid Arthritis**: specific subtype — symmetric small-joint swelling + morning stiffness; broader Arthritis includes larger joints and activity-triggered stiffness.
- Rule: **Swollen joints + activity-related stiffness (walking/running discomfort) + neck muscle stiffness/weakness = Arthritis**.
- #lesson #arthritis [[differential-musculoskeletal]]


<!-- 2026-12-16 19:03:45 [01a281f4] -->

<!-- 2026-12-16 [case-75] -->

## Case #75 — Impetigo (classifier: correct ✓)
**Symptoms:** Rashes on face, small sores around nose, yellow fluid from sores, extremely painful sores.
**Correct diagnosis:** Impetigo

### Pattern / Distinguishing clues
- **Facial rash + perinasal small sores + yellow (honey-colored) fluid discharge + pain** = classic Impetigo (superficial bacterial skin infection).
- **Yellow/purulent discharge** from sores = hallmark honey-colored crusting of Impetigo.
- **Perinasal location** is highly characteristic of Impetigo.
- vs **Herpes Simplex**: perioral/perinasal sores but HSV = grouped vesicles, clear discharge, burning/tingling prodrome; NOT yellow pus.
- vs **Acne**: facial lesions but NO honey-colored crusting or perinasal sores.
- vs **Chickenpox**: widespread rash in multiple stages + fever; NOT localized yellow-crusting perinasal sores.
- Rule: **Facial rash + perinasal sores + yellow (honey-colored) discharge + pain = Impetigo**.
- #lesson #impetigo [[differential-dermatological]]


<!-- 2026-12-16 19:05:36 [01a281f6] -->

<!-- 2026-12-16 [case-76] -->

## Case #76 — Dimorphic Hemorrhoids vs Hemorrhoids (classifier: wrong ✗)
**Symptoms:** Difficult bowel movements, painful defecation, anal bleeding during defecation, extreme anal discomfort/pain.
**Correct diagnosis:** Dimorphic Hemorrhoids
**Classifier error:** Predicted Hemorrhoids

### Pattern / Distinguishing clues
- **Dimorphic Hemorrhoids** = both **internal AND external hemorrhoids** present simultaneously — the "dimorphic" (two-form) distinction is critical.
- Symptoms here are severe and combined: **difficult passage + extreme pain + bleeding + intense anal discomfort** — the severity and combination of obstructive difficulty (internal) with acute external pain/discomfort suggests both types coexist.
- **Plain Hemorrhoids** (simple/single type): may present with bleeding (internal) OR pain/discomfort (external), but typically NOT both at this combined intensity.
- Key differentiator: **extreme pain + bleeding + difficulty together** at high intensity → lean toward **Dimorphic Hemorrhoids** over simple Hemorrhoids.
- vs **Anal Fissure**: also causes painful defecation + bleeding, but fissure = a tear in anal mucosa; NO internal hemorrhoid bulge; pain is sharp/cutting, often with fresh bright-red blood on tissue.
- Rule: **Difficult + painful defecation + anal bleeding + extreme anal discomfort (all combined, severe) = Dimorphic Hemorrhoids** (not simple Hemorrhoids).
- #lesson #dimorphic-hemorrhoids #hemorrhoids [[differential-GI]]


<!-- 2026-12-16 19:07:12 [01a281f7] -->

<!-- 2026-12-16 [case-77] -->

## Case #77 — Psoriasis vs Eczema (classifier: wrong ✗)
**Symptoms:** Red, inflamed skin around mouth/nose/eyes; itchy and uncomfortable; noticeable nail inflammation.
**Correct diagnosis:** Psoriasis
**Classifier error:** Predicted Eczema

### Pattern / Distinguishing clues
- **Nail inflammation** is the decisive differentiator → Psoriasis commonly causes nail changes (pitting, onycholysis, nail bed inflammation). Eczema does NOT cause nail inflammation.
- **Facial red/inflamed skin** (perioral, perinasal, periocular) overlaps with Eczema, but Psoriasis lesions are well-defined erythematous plaques; Eczema lesions are poorly defined, often with weeping/crusting.
- **Itching** is shared but Eczema itch is typically more intense, with vesicles/oozing; Psoriasis itch is present but milder relative to inflammation.
- vs **Eczema**: no nail involvement; flexural distribution (elbow/knee creases); vesicles, oozing, and crusting; allergen/irritant triggers.
- vs **Rosacea**: central facial redness/flushing + pustules; no nail changes; no well-defined plaques.
- Rule: **Facial redness/inflammation (perioral/perinasal/periocular) + nail inflammation = Psoriasis** (nail involvement rules out Eczema).
- #lesson #psoriasis #eczema [[differential-dermatological]]


<!-- 2026-12-16 19:09:19 [01a281f9] -->

<!-- 2026-12-16 [case-78] -->

## Case #78 — GERD (classifier: wrong ✗)
**Symptoms:** Loss of appetite, difficulty swallowing (dysphagia), early satiety/lingering fullness after small meals, heartburn, nausea, tingling sensation in throat.
**Correct diagnosis:** Gastroesophageal Reflux Disease (GERD)

### Pattern / Distinguishing clues
- **Throat tingling** is a key GERD marker — acid refluxing into the pharynx/larynx (laryngopharyngeal reflux) causes tingling, tickling, or globus sensation.
- **Dysphagia** in GERD = esophageal inflammation/spasm from repeated acid exposure; NOT tumor-related.
- **Early satiety + loss of appetite** occur secondary to esophageal/upper GI discomfort from reflux.
- **Heartburn + nausea** are classic GERD pillars.
- vs **Peptic Ulcer Disease**: epigastric pressure/pain, nausea — but NOT throat tingling or dysphagia.
- vs **Esophageal Cancer**: progressive dysphagia (solids → liquids), weight loss — heartburn/throat tingling NOT dominant.
- vs **Gastroparesis**: early satiety + nausea, but lacks heartburn and throat sensations.
- Rule: **Heartburn + throat tingling + nausea + dysphagia + early satiety (after small meals) = GERD**.
- #lesson #GERD [[differential-GI]]


<!-- 2026-12-16 19:11:06 [01a281fb] -->

<!-- 2026-12-16 [case-79] -->

## Case #79 — Allergy (classifier: correct ✓)
**Symptoms:** Throat tickle, fatigue, dry skin, occasional ocular edema.
**Correct diagnosis:** Allergy

### Pattern / Distinguishing clues
- **Ocular edema** is the key differentiator — histamine-driven periorbital/conjunctival swelling is hallmark of allergic response.
- **Throat tickle** = allergic pharyngitis / postnasal drip, not acid-driven (vs GERD's burning throat tingling).
- **Dry skin** reflects atopic tendency common in allergic individuals.
- **Fatigue** = chronic immune activation / disrupted sleep from symptoms.
- vs **GERD**: burning throat sensation (not tickle), heartburn, nausea — NO ocular edema.
- vs **Eczema**: dry itchy skin patches/vesicles — NO throat tickle or ocular edema.
- vs **Hypothyroidism**: fatigue + dry skin — but NO throat tickle or ocular edema; expect weight gain, cold intolerance.
- Rule: **Throat tickle + ocular edema + dry skin + fatigue = Allergy** (ocular edema is the decisive pointer).
- #lesson #allergy [[differential-ENT]] [[differential-dermatological]]


<!-- 2026-12-16 19:12:46 [01a281fc] -->

<!-- 2026-12-16 [case-80] -->

## Case #80 — Acne (classifier: correct ✓)
**Symptoms:** Skin rash, pus-filled pimples (pustules), blackheads (comedones), skin scarring.
**Correct diagnosis:** Acne

### Pattern / Distinguishing clues
- **Pustules + blackheads (comedones)** together are the hallmark of **Acne vulgaris** — no other condition produces this specific combination.
- **Blackheads (open comedones)** = plugged hair follicles; unique to acne, not seen in Eczema, Psoriasis, or Rosacea.
- **Pustules** = infected/inflamed follicles; also seen in Rosacea but WITHOUT blackheads.
- **Scarring** results from deep inflammatory acne lesions damaging the dermis.
- vs **Rosacea**: facial flushing, pustules — but NO blackheads/comedones; triggered by heat/alcohol/spicy food.
- vs **Eczema**: itchy dry patches/vesicles — NO pustules or blackheads.
- vs **Psoriasis**: red scaly plaques, nail changes — NO pustules or blackheads.
- Rule: **Pustules + blackheads/comedones + scarring = Acne** (comedones are the decisive differentiator).
- #lesson #acne [[differential-dermatological]]


<!-- 2026-12-16 19:15:14 [01a281fe] -->

<!-- 2026-12-16 [case-82] -->

## Case #82 — Psoriasis vs Stevens-Johnson Syndrome (classifier error)
**Symptoms:** Joint discomfort, skin peeling in various places on the body.
**Correct diagnosis:** Psoriasis
**Classifier error:** Predicted Stevens-Johnson Syndrome

### Pattern / Distinguishing clues
- **Skin peeling + joint discomfort** = **Psoriasis** (psoriatic plaques with scaling/peeling + psoriatic arthritis affecting ~30% of patients).
- **Stevens-Johnson Syndrome (SJS)** is an acute, life-threatening emergency: rapid-onset painful skin detachment/blistering triggered by a drug or infection, with **mucous membrane involvement** (eyes, mouth, genitals), **fever**, and **systemic toxicity** — entirely different picture.
- **Chronicity is the key**: Psoriasis is a chronic, relapsing inflammatory condition; SJS is a sudden acute crisis.
- **Mucosal involvement** is the decisive SJS marker — absent in Psoriasis.
- vs **SJS**: drug/infection trigger, mucosal erosions, acute systemic illness, painful blistering — NOT chronic joint pain or scaling.
- vs **Eczema**: dry itchy patches — NO joint involvement.
- vs **Rheumatoid Arthritis**: joint involvement — NO skin plaques/peeling.
- Rule: **Chronic skin peeling/scaling + joint discomfort (no mucosal lesions, no acute trigger, no systemic toxicity) = Psoriasis**.
- #lesson #psoriasis #stevens-johnson-syndrome [[differential-dermatological]] [[differential-musculoskeletal]]


<!-- 2026-12-16 19:16:52 [01a28200] -->

<!-- 2026-12-16 [case-83] -->

## Case #83 — Fungal Infection vs Eczema (classifier error)
**Symptoms:** Itching, skin rash, skin discoloration patches (different hue), firm pimples/papules.
**Correct diagnosis:** Fungal infection
**Classifier error:** Predicted Eczema

### Pattern / Distinguishing clues
- **Skin discoloration (patches of different hue) + itching + rash** = hallmark of **Fungal infection** (tinea versicolor → hypo/hyperpigmented patches; ringworm → ring-shaped rash with color change).
- **Firm papules** can occur in fungal skin infections (Malassezia folliculitis, Majocchi's granuloma) — NOT a feature of Eczema.
- **Eczema** = dry/scaly intensely itchy patches, often weeping/crusting vesicles, flexural distribution — no discrete color-change patches of different hue, no firm papules.
- **Color-change patches** are the decisive differentiator: present in Fungal infection, absent in Eczema.
- vs **Eczema**: weeping/crusty or dry lichenified skin — NO color-change patches, NO firm papules.
- vs **Psoriasis**: silvery scaly plaques — no hue-change patches.
- vs **Acne**: comedones + pustules — no color-change patches.
- Rule: **Itching + rash + skin color-change patches of different hue (± firm papules) = Fungal infection**, NOT Eczema.
- #lesson #fungal-infection #eczema [[differential-dermatological]]


<!-- 2026-12-16 19:18:24 [01a28201] -->

<!-- 2026-12-16 [case-84] -->

## Case #84 — Varicose Veins (classifier correct)
**Symptoms:** Unusual skin around leg veins, large bruise-like appearance, frequent cramps during sprinting/running.
**Correct diagnosis:** Varicose Veins

### Pattern / Distinguishing clues
- **Visible vein abnormality in legs + bruise-like skin discoloration around veins + exercise-induced cramps** = **Varicose Veins**.
- Bruise-like skin = hemosiderin staining / venous skin changes from chronic blood pooling in dilated superficial veins.
- Exercise cramps = impaired venous return → muscle hypoxia during activity.
- vs **PAD**: claudication cramps during walking/exercise BUT arterial cause — NO visible vein changes or bruise-like skin patches.
- vs **DVT**: rest pain, swelling, warmth — not surface vein bruising pattern; more acute/systemic.
- vs **Cellulitis**: infection signs (redness, warmth, fever) — not vein-pattern bruising or exercise cramps.
- Rule: **Visible leg vein changes + bruise-like skin around veins + activity-triggered cramps = Varicose Veins**.
- #lesson #varicose-veins [[differential-vascular]]


<!-- 2026-12-16 19:20:04 [01a28203] -->

<!-- 2026-12-16 [case-85] -->

## Case #85 — Dengue (classifier correct)
**Symptoms:** Skin rash covering entire body, red and swollen rash (worse on arms and legs), loss of appetite.
**Correct diagnosis:** Dengue

### Pattern / Distinguishing clues
- **Widespread red, swollen rash (whole body, prominent on limbs) + loss of appetite** = classic **Dengue** presentation.
- Dengue rash: typically appears 2–5 days after fever onset, maculopapular or confluent erythematous, often spreads from trunk to extremities — can be itchy.
- Loss of appetite is a consistent systemic symptom in dengue due to the febrile/viral illness.
- vs **Measles**: rash starts on face/hairline and spreads downward; Koplik's spots (white oral lesions) are pathognomonic.
- vs **Chickenpox (Varicella)**: vesicular rash (fluid-filled blisters) in various stages — NOT flat red swollen patches; starts on trunk.
- vs **Allergic reaction/Urticaria**: hives, often triggered by allergen exposure — no systemic viral context, no appetite loss.
- vs **Scarlet Fever**: sandpaper-like rash, strawberry tongue, associated with strep throat.
- vs **Eczema**: chronic, flexural, dry/scaly — not acute full-body red swollen rash.
- Rule: **Acute full-body red swollen rash (worse on limbs) + appetite loss (in tropical/febrile context) = Dengue**.
- #lesson #dengue [[differential-dermatological]] [[differential-infectious]]


<!-- 2026-12-16 19:21:36 [01a28204] -->

<!-- 2026-12-16 [case-86] -->

## Case #86 — Acne (classifier correct)
**Symptoms:** Non-hereditary rash, blackheads, pus-filled pimples, sensitive skin.
**Correct diagnosis:** Acne

### Pattern / Distinguishing clues
- **Blackheads (open comedones) + pus-filled pimples (pustules) + skin sensitivity** = classic **Acne vulgaris**.
- Blackheads are pathognomonic of comedonal acne; pustules signal inflammatory involvement.
- Skin sensitivity is a common accompanying complaint due to inflammation.
- vs **Rosacea**: facial redness/flushing, burning, telangiectasia — NO blackheads or comedones.
- vs **Folliculitis**: pustules around hair follicles but NO comedones/blackheads.
- vs **Fungal infection (Malassezia folliculitis)**: firm papules, color-change patches — NO blackheads or classic pustules.
- vs **Eczema**: dry, scaly, intensely itchy patches in flexural areas — NO blackheads or pus-filled pimples.
- vs **Perioral Dermatitis**: small papules/pustules around mouth — no blackheads.
- Rule: **Blackheads + pus-filled pimples (pustules) + skin sensitivity = Acne**.
- #lesson #acne [[differential-dermatological]]


<!-- 2026-12-16 19:23:18 [01a28206] -->

<!-- 2026-12-16 [case-87] -->

## Case #87 — Hypertension (classifier correct)
**Symptoms:** Headache (days), chest pain (days), worsening dizziness and loss of balance.
**Correct diagnosis:** Hypertension

### Pattern / Distinguishing clues
- **Persistent headache + chest pain + progressive dizziness/loss of balance** = **Hypertension**.
- Occipital/generalized headache is a classic sign of elevated BP.
- Chest pain reflects increased cardiac workload (elevated afterload).
- Dizziness and balance disturbance = cerebrovascular effects of sustained hypertension.
- vs **Cervical Spondylosis**: neck pain + balance issues — but NO chest pain or hypertensive headache.
- vs **Migraine**: unilateral headache + photophobia/nausea — no chest pain or balance loss.
- vs **MI**: chest pain prominent but NO headache or balance disturbance pattern.
- vs **Stroke/TIA**: focal neurological deficit — hypertension is underlying cause; multi-day progressive course without focal deficit = hypertensive rather than completed stroke.
- Rule: **Multi-day headache + chest pain + worsening dizziness/balance loss = Hypertension**.
- #lesson #hypertension [[differential-cardiovascular]] [[differential-neurological]]


<!-- 2026-12-16 19:25:15 [01a28208] -->

<!-- 2026-12-16 [case-88] -->

## Case #88 — Pneumonia (classifier correct)
**Symptoms:** Profuse sweating, air hunger (dyspnea), excess mucus in throat, malaise, pounding heart (tachycardia), chest ache, reddish/blood-tinged sputum.
**Correct diagnosis:** Pneumonia

### Pattern / Distinguishing clues
- **Reddish (rust-colored) sputum + dyspnea + chest ache + profuse sweating** = **Pneumonia**.
- Rust-colored sputum is pathognomonic of bacterial pneumonia (classic: *S. pneumoniae*).
- Dyspnea + tachycardia = hypoxia from lung consolidation impairing gas exchange.
- Sweating + malaise = systemic infectious/febrile response.
- vs **Bronchitis**: productive cough but NO blood-tinged sputum, no significant air hunger.
- vs **TB**: also blood-tinged sputum + night sweats — but chronic/subacute course vs. acute onset of pneumonia.
- vs **Heart Failure**: dyspnea + sweating — but sputum is frothy/pink, not rust-colored; peripheral edema present.
- vs **Pulmonary Embolism**: sudden dyspnea + chest pain — no productive cough with reddish sputum.
- Rule: **Acute dyspnea + rust/reddish sputum + chest pain + profuse sweating = Pneumonia**.
- #lesson #pneumonia [[differential-respiratory]] [[differential-infectious]]


<!-- 2026-12-16 19:27:02 [01a28209] -->

<!-- 2026-12-16 [case-89] -->

## Case #89 — Dengue (classifier correct)
**Symptoms:** Severe muscle pain (limiting movement), loss of appetite, nausea/vomiting, leg pain, back pain.
**Correct diagnosis:** Dengue

### Pattern / Distinguishing clues
- **Intense myalgia (legs, back) + nausea/vomiting + anorexia, NO respiratory symptoms** = **Dengue**.
- Dengue = "breakbone fever": severe muscle and bone/joint pain is a defining hallmark.
- Systemic viral response causes GI symptoms (nausea, vomiting, appetite loss).
- vs **Malaria**: similar fever + myalgia + nausea — but malaria has cyclical rigors/chills; dengue myalgia is more extreme.
- vs **Chikungunya**: joint pain + fever — but arthritic/swollen joints vs. dengue's deep muscle/bone pain.
- vs **Typhoid**: anorexia + nausea + body pain — but stepwise prolonged fever, abdominal predominance, rose spots.
- vs **Influenza**: myalgia + nausea — but flu has prominent respiratory symptoms (cough, sore throat); dengue does not.
- Rule: **Severe myalgia (legs/back) + nausea/anorexia + no respiratory symptoms = Dengue**.
- #lesson #dengue [[differential-infectious]] [[differential-viral]]


<!-- 2026-12-16 19:29:00 [01a2820b] -->

<!-- 2026-12-16 [case-90] -->

## Case #90 — Impetigo (classifier correct)
**Symptoms:** Small red sores near nose and neck (initial), high fever, sores become more painful and inflamed over days.
**Correct diagnosis:** Impetigo

### Pattern / Distinguishing clues
- **Small red sores near nose/neck + fever + progressive pain and inflammation** = **Impetigo**.
- Impetigo classically starts around the nose and mouth (face) and neck — areas where bacteria (*S. aureus* or *S. pyogenes*) easily colonize skin breaks.
- Sores begin as small red lesions that blister, rupture, and crust over; inflammation and pain worsen as infection spreads.
- High fever indicates systemic response to bacterial skin infection.
- vs **Herpes Simplex**: also sores near nose/mouth — but herpes causes grouped vesicles with burning/tingling; not typically inflamed spreading plaques; fever less prominent.
- vs **Chickenpox**: widespread vesicular rash + fever — but lesions are generalized (not localized to face/neck) and pruritic.
- vs **Cellulitis**: spreading skin inflammation + fever — but no initial discrete small sores/blisters; diffuse redness and swelling of deeper skin.
- vs **Shingles**: painful skin lesions — but follows a dermatomal distribution; older patients; preceded by burning pain.
- Rule: **Small red sores starting near nose/neck + fever + progressive inflammation = Impetigo**.
- #lesson #impetigo [[differential-dermatological]] [[differential-infectious]]


<!-- 2026-12-16 19:31:00 [01a2820d] -->

<!-- 2026-12-16 [case-91] -->

## Case #91 — Jaundice (classifier correct)
**Symptoms:** Itching, nausea, fatigue, fever, weight loss, dark/black urine, yellow rash (icteric skin), stomach ache.
**Correct diagnosis:** Jaundice

### Pattern / Distinguishing clues
- **Yellow skin + dark (black/cola) urine + pruritus + nausea + fatigue** = hallmark **Jaundice** cluster.
- Dark urine = conjugated bilirubin spilling into urine (bilirubinuria).
- Pruritus = bile salt deposition in skin from biliary obstruction or hepatocellular dysfunction.
- Fever + weight loss = red flags for underlying etiology (viral hepatitis, cholangitis, biliary malignancy).
- Stomach ache = liver capsule stretch or biliary colic.
- vs **Malaria**: fever + possible jaundice — but malaria = cyclical chills/rigors; pruritus and yellow rash not primary features.
- vs **Leptospirosis**: fever + jaundice — but adds conjunctival suffusion, severe myalgia, exposure to water/animals.
- vs **Hepatitis**: jaundice is a *symptom* of hepatitis; if yellow skin + dark urine are the dominant presentation, label as Jaundice.
- vs **Dengue**: nausea + fatigue + fever — but dengue has intense "breakbone" myalgia; NO yellow skin or dark urine.
- Rule: **Yellow skin/rash + dark urine + itch + nausea + fatigue ± abdominal pain ± fever = Jaundice**.
- #lesson #jaundice [[differential-hepatic]] [[differential-GI]]


<!-- 2026-12-16 19:32:47 [01a2820f] -->

<!-- 2026-12-16 [case-92] -->

## Case #92 — Malaria (classifier correct)
**Symptoms:** Intense itching, chills, vomiting, high fever, profuse sweating, headache, nausea, muscle pain.
**Correct diagnosis:** Malaria

### Pattern / Distinguishing clues
- **Fever + chills/rigors + profuse sweating (paroxysmal triad)** is the hallmark of **Malaria**.
- Nausea/vomiting, headache, and myalgia are common accompanying symptoms.
- Itching can occur in malaria (esp. *P. vivax* or as drug reaction).
- vs **Dengue**: both have fever + myalgia + nausea — but dengue = severe "breakbone" pain, NO cyclical chills/sweats, possible rash; malaria = paroxysmal chills→fever→sweats.
- vs **Typhoid**: fever + headache + GI symptoms — but typhoid = stepwise prolonged fever, abdominal pain, rose spots; no prominent chills/rigors.
- vs **Influenza**: fever + myalgia + headache — flu adds respiratory symptoms (cough, sore throat); malaria does not.
- vs **Jaundice**: fever + nausea — jaundice = yellow skin + dark urine + pruritus dominant; malaria = paroxysmal fever cycle dominant.
- Rule: **Paroxysmal high fever + chills/rigors + sweating + headache + nausea/vomiting + myalgia = Malaria**.
- #lesson #malaria [[differential-infectious]] [[differential-parasitic]]


<!-- 2026-12-16 19:34:47 [01a28210] -->

<!-- 2026-12-16 [case-93] -->

## Case #93 — Typhoid (classifier correct)
**Symptoms:** Chills, fever, severe abdominal pain, general malaise.
**Correct diagnosis:** Typhoid

### Pattern / Distinguishing clues
- **Fever + chills + severe abdominal pain + malaise** = hallmark **Typhoid** presentation.
- Typhoid (*Salmonella typhi*) = prolonged/stepwise fever, abdominal pain, systemic toxicity/malaise.
- vs **Malaria**: both have fever + chills — but malaria = paroxysmal chills→fever→sweats + headache + myalgia; abdominal pain NOT dominant. Typhoid = sustained fever + abdominal pain dominant.
- vs **Gastroenteritis**: abdominal pain + fever — but typhoid has stronger systemic component (chills, malaise, prolonged fever) over acute vomiting/diarrhoea.
- vs **Appendicitis**: severe abdominal pain + fever — but appendicitis lacks systemic chills and infectious fever pattern of enteric disease.
- Rule: **Fever + chills + severe abdominal pain + malaise (no paroxysmal sweat cycle, no respiratory symptoms) = Typhoid**.
- #lesson #typhoid [[differential-infectious]] [[differential-GI]]


<!-- 2026-12-16 19:36:33 [01a28212] -->

<!-- 2026-12-16 [case-94] -->

## Case #94 — Urinary Tract Infection (classifier correct)
**Symptoms:** Blood in urine (hematuria), nausea/queasiness when urinating, frequent low-grade/near fever.
**Correct diagnosis:** Urinary Tract Infection (UTI)

### Pattern / Distinguishing clues
- **Hematuria + urination-associated nausea + low-grade fever** = hallmark **UTI** presentation.
- Hematuria signals mucosal irritation/infection in the urinary tract; nausea during urination reflects urethral/bladder inflammation.
- vs **Kidney Stones**: also cause hematuria + nausea — but kidney stones = severe colicky flank/loin pain as dominant feature; UTI = infective symptoms (fever) without intense pain.
- vs **Pyelonephritis**: upper UTI spectrum — adds HIGH fever, rigors, and costovertebral angle (flank) tenderness; lower UTI (cystitis) stays with hematuria + dysuria + low-grade fever.
- vs **Prostatitis**: similar urinary irritation — adds perineal/pelvic pain, possible urinary retention.
- Rule: **Hematuria + nausea on urination + low-grade fever (no severe flank pain, no rigors) = UTI (lower urinary tract)**.
- #lesson #uti [[differential-urological]] [[differential-infectious]]


<!-- 2026-12-16 19:41:45 [01a28217] -->

<!-- 2026-12-16 [case-95] -->

## Case #95 — Urinary Tract Infection (classifier failed to answer)
**Symptoms:** Blood in urine (hematuria), nausea while urinating, high temperature/fever.
**Correct diagnosis:** Urinary Tract Infection (UTI)

### Pattern / Distinguishing clues
- **Hematuria + urination-associated nausea + fever** = UTI, regardless of fever magnitude.
- Classifier error: produced no answer despite textbook UTI presentation — similar to Case #94 (same triad, low-grade fever) where classifier was correct.
- Key lesson: UTI fever can be **low-grade (cystitis)** or **high (pyelonephritis)**; fever intensity alone should not prevent a UTI diagnosis when hematuria + urination nausea are present.
- vs **Kidney Stones**: hematuria + nausea — but dominant severe colicky flank pain; no fever typically.
- vs **Pyelonephritis**: upper UTI spectrum (UTI + high fever + flank/costovertebral angle tenderness + rigors).
- Rule: **Blood in urine + nausea on urination + fever = UTI**. Do not withhold diagnosis due to fever being described as "high."
- #lesson #uti #classifier-failure [[differential-urological]] [[differential-infectious]]


<!-- 2026-12-16 19:46:21 [01a2821b] -->

<!-- 2026-12-16 [case-96] -->

## Case #96 — Typhoid (classifier failed to answer)
**Symptoms:** Intermittent diarrhea, stomach aches, vomiting.
**Correct diagnosis:** Typhoid

### Pattern / Distinguishing clues
- Typhoid does NOT always present with fever/chills/malaise — **GI symptoms alone (diarrhea + vomiting + abdominal pain) can be the full presentation**.
- Classifier error: produced no answer despite a valid enteric (Typhoid) symptom cluster.
- vs **Gastroenteritis / Food Poisoning**: overlap is high — Typhoid is more prolonged and systemic; isolated acute episodes favor food poisoning/gastroenteritis.
- Rule: **Intermittent diarrhea + stomach ache + vomiting = Typhoid is on the differential**; do not require fever or chills to be explicitly stated before answering.
- #lesson #typhoid #classifier-failure [[differential-GI]] [[differential-infectious]]


<!-- 2026-12-16 19:50:18 [01a2821f] -->

<!-- 2026-12-16 [case-97] -->

## Case #97 — Hypertension (classifier: Cervical Spondylosis ✗)
**Symptoms:** Lightheadedness, unsteadiness on feet, difficulty focusing/concentrating.
**Correct diagnosis:** Hypertension

### Pattern / Distinguishing clues
- **Lightheadedness + poor concentration** are classic cerebrovascular/perfusion symptoms of **Hypertension** — elevated BP reduces cerebral autoregulation, causing dizziness, cognitive fog, and unsteadiness.
- **Cervical Spondylosis** can cause dizziness and balance problems via vertebral artery compression or myelopathy — but its hallmarks are **neck pain, limb stiffness, and neurological deficits** (see Case #2). Absent neck pain or stiffness should steer away from cervical spondylosis.
- Key distinguishing rule: **Dizziness/unsteadiness + cognitive difficulty (poor focus/concentration) WITHOUT neck pain or limb stiffness = Hypertension**, not Cervical Spondylosis.
- Hypertension can present with no chest pain or headache — cognitive symptoms and dizziness alone are sufficient.
- vs **Cervical Spondylosis**: requires neck pain + neurological limb signs (stiffness, balance loss from myelopathy); dizziness is secondary to structural compression.
- vs **Anemia**: lightheadedness + poor concentration can overlap — but anemia typically also shows fatigue, pallor, shortness of breath.
- Rule: **Lightheadedness + unsteadiness + cognitive fog (no neck pain, no limb stiffness) = Hypertension**.
- #lesson #hypertension #classifier-error [[differential-cardiovascular]] [[differential-neurological]]


<!-- 2026-12-16 19:52:57 [01a28221] -->

<!-- 2026-12-16 [case-98] -->

## Case #98 — Malaria (classifier: correct ✓)
**Symptoms:** High fever, chills, severe itching, headache, profuse sweating, nausea, muscle ache.
**Correct diagnosis:** Malaria

### Pattern / Distinguishing clues
- **Fever + chills + profuse sweating + headache + myalgia + nausea** = core Malaria presentation (Plasmodium cyclical infection).
- **Severe itching** can accompany Malaria (immune response or chloroquine-related); its presence alongside the fever-chills-sweat triad supports Malaria.
- vs **Typhoid**: fever + nausea + headache overlap — Typhoid has GI-dominant symptoms (diarrhea, vomiting, stomach ache) and lacks the chills-sweat cycle and itching.
- vs **Dengue**: fever + headache + myalgia overlap — Dengue adds retro-orbital pain, rash, severe bone pain; chills and itching less typical.
- Rule: **Fever + chills + sweating + headache + myalgia + nausea (± itching) = Malaria**.
- #lesson #malaria [[differential-infectious]] [[differential-febrile]]


<!-- 2026-12-16 19:54:42 [01a28223] -->

<!-- 2026-12-16 [case-99] -->

## Case #99 — Drug Reaction (classifier: COVID-19 ✗)
**Symptoms:** Change in taste, change in smell, metallic aftertaste on tongue, occasional severe joint pain, occasional severe muscular pain.
**Correct diagnosis:** Drug Reaction
**Classifier error:** COVID-19

### Pattern / Distinguishing clues
- **Metallic aftertaste** is a classic hallmark of **Drug Reaction** (many medications cause dysgeusia/metallic taste: metronidazole, metformin, antibiotics, chemotherapy agents, etc.).
- Altered taste and smell can appear in both Drug Reaction and COVID-19 — but in COVID-19 the loss/alteration is typically **anosmia/ageusia** (complete or near-complete loss), not a metallic quality.
- **Metallic taste specifically** = strong pointer toward Drug Reaction, NOT COVID-19.
- **Severe joint and muscle pain** (myalgia/arthralgia) can occur as a drug side effect (e.g., statins → myalgia; fluoroquinolones → tendinopathy/arthralgia).
- COVID-19 does cause myalgia and anosmia/ageusia — but the **metallic taste** distinguishes Drug Reaction: COVID-19 does not produce a metallic aftertaste.
- vs **COVID-19**: anosmia + ageusia + myalgia + fever/cough/respiratory symptoms; no metallic taste.
- Rule: **Metallic aftertaste + altered taste/smell + joint/muscle pain (no respiratory/fever symptoms) = Drug Reaction, not COVID-19**.
- #lesson #drug-reaction #classifier-error [[differential-toxicology]] [[differential-COVID]]


<!-- 2026-12-16 19:57:28 [01a28225] -->

<!-- 2026-12-16 [case-101] -->

## Case #101 — Common Cold (classifier: Allergy ✗)
**Symptoms:** Sneezing, runny nose, chills, fatigue, coughing, high fever.
**Correct diagnosis:** Common Cold
**Classifier error:** Allergy

### Pattern / Distinguishing clues
- **High fever** is the single strongest differentiator: **Allergy does NOT cause fever**. Common Cold frequently does.
- **Chills + fatigue** are systemic/infectious symptoms — present in Common Cold, absent in Allergy.
- Sneezing + runny nose are shared by both — but in Allergy they occur without fever, chills, or significant fatigue.
- **Cough** can appear in both, but combined with fever and chills it strongly points to Common Cold.
- vs **Allergy**: sneezing + runny nose + itchy eyes (no fever, no chills, no significant fatigue) — triggered by allergens; purely immune/histamine-mediated, no systemic infection.
- vs **Influenza**: similar presentation but flu typically has more severe/abrupt onset, higher fever, pronounced myalgia — overlap is significant; Common Cold is generally milder.
- Rule: **Sneezing + runny nose + cough + HIGH FEVER + chills + fatigue = Common Cold (or Flu), NOT Allergy. Fever rules out Allergy.**
- #lesson #common-cold #classifier-error [[differential-respiratory]] [[differential-infectious]]


<!-- 2026-12-16 19:59:25 [01a28227] -->

<!-- 2026-12-16 [case-102] -->

## Case #102 — Allergy (classifier: Allergy ✓)
**Symptoms:** Wheezing, breathing problems, frequent headaches, fever, exhaustion.
**Correct diagnosis:** Allergy
**Classifier answer:** Allergy ✓

### Pattern / Distinguishing clues
- **Wheezing + breathing difficulty** are hallmark features of **allergic asthma** — a key Allergy subtype.
- **Headache + exhaustion** are common systemic accompaniments of Allergy.
- ⚠️ **Nuance on fever**: Prior rule stated "Allergy never causes fever" (Case #101). This case has fever yet is confirmed Allergy — fever may be coincidental or due to allergic inflammation. Do NOT use fever alone to exclude Allergy when wheezing/asthma symptoms strongly dominate.
- vs **Common Cold**: sneezing + runny nose + fever + chills, without prominent wheezing.
- vs **Asthma**: wheezing + breathlessness, often triggered by allergens; Allergy category here includes allergic asthma with systemic symptoms.
- Rule: **Wheezing + breathing difficulty + headache + fatigue = Allergy (allergic asthma)**; fever presence does not automatically exclude Allergy if respiratory/allergic pattern dominates.
- #lesson #allergy #classifier-correct [[differential-respiratory]] [[differential-infectious]]


<!-- 2026-12-16 20:01:17 [01a28229] -->

<!-- 2026-12-16 [case-103] -->

## Case #103 — Peptic Ulcer Disease (classifier: Stomach Cancer ✗)
**Symptoms:** Bloating, uneasiness, weight loss, loss of appetite, dark/tarry stools, blood in vomit (hematemesis).
**Correct diagnosis:** Peptic Ulcer Disease
**Classifier answer:** Stomach Cancer ✗

### Pattern / Distinguishing clues
- **Dark/tarry stools (melena) + hematemesis** are hallmark signs of **upper GI bleeding** — the classic acute complication of a **bleeding peptic ulcer**.
- Weight loss + loss of appetite + bloating overlap with Stomach Cancer, but **melena + hematemesis together** are a stronger pointer to PUD than to malignancy.
- Stomach Cancer: progressive weight loss, early satiety, persistent epigastric pain, indigestion — bleeding signs are less prominent/acute.
- Rule: **Melena + hematemesis + bloating + weight loss + anorexia = Peptic Ulcer Disease (bleeding ulcer), not Stomach Cancer.**
- #lesson #peptic-ulcer-disease #classifier-error [[differential-GI]] [[differential-oncology]]


<!-- 2026-12-16 20:03:18 [01a2822b] -->

<!-- 2026-12-16 [case-104] -->

## Case #104 — Fungal Infection (classifier: Fungal Infection ✓)
**Symptoms:** Itchy skin, rash all over body, skin discoloration (altered hue in spots), lumps and knot-like pimples.
**Correct diagnosis:** Fungal Infection

### Pattern / Distinguishing clues
- **Itchy rash + skin discoloration (patches of altered hue) + nodular/knot-like pimples** are the hallmark triad of Fungal Infection.
- Skin discoloration patches are a key feature — seen in tinea versicolor and other dermatophyte infections.
- Nodular/lumpy pimple-like lesions alongside rash further distinguish Fungal Infection from Allergy.
- vs **Allergy**: urticarial hives/wheals, no discoloration, no nodular lesions; triggered by allergen.
- vs **Common Cold / systemic infections**: no skin discoloration or nodular lesions.
- Rule: **Itchy rash + skin color change (discoloration) + knot-like pimples/lumps = Fungal Infection**.
- #lesson #fungal-infection #classifier-correct [[differential-dermatology]]


<!-- 2026-12-16 20:05:34 [01a2822d] -->

<!-- 2026-12-16 [case-105] -->

## Case #105 — Bronchial Asthma (classifier: Pneumonia ✗)
**Symptoms:** High fever, weakness/fatigue, productive cough (mucous), emotional distress/irritability.
**Correct diagnosis:** Bronchial Asthma

### Pattern / Distinguishing clues
- **High fever + productive mucous cough + fatigue** overlaps with Pneumonia but can occur in infection-triggered **Bronchial Asthma exacerbations**.
- **Pneumonia** distinguishing features: chills, chest pain, purulent/rusty sputum, more acute infectious picture — these were absent here.
- **Bronchial Asthma** can present with fever (especially infection-triggered), mucous cough, weakness, and notably **emotional upset/irritability** — the latter is a recurring feature in asthma cases in this dataset.
- Rule: **Fever + mucous cough + fatigue + emotional upset, WITHOUT chills/chest pain/purulent sputum = Bronchial Asthma over Pneumonia.**
- #lesson #bronchial-asthma #classifier-error [[differential-respiratory]]


<!-- 2026-12-16 20:07:32 [01a2822e] -->

<!-- 2026-12-16 [case-106] -->

## Case #106 — Varicose Veins (classifier: Varicose Veins ✓)
**Symptoms:** Prominent/bulging veins on calves, discomfort, inability to stand for long periods, leg pain similar to cramps.
**Correct diagnosis:** Varicose Veins

### Pattern / Distinguishing clues
- **Prominent/bulging calf veins + leg cramping pain + worsens with prolonged standing** = classic Varicose Veins presentation.
- Pain that worsens with standing/prolonged upright posture is a key feature — venous pooling in incompetent veins causes pressure and cramp-like aching.
- vs **Deep Vein Thrombosis (DVT)**: DVT has swelling, warmth, redness, and unilateral leg pain — not simply prominent surface veins with cramps on standing.
- vs **Peripheral Artery Disease**: PAD causes cramping on walking (claudication) that is relieved by rest — not specifically linked to standing or visible vein prominence.
- Rule: **Visible bulging veins (especially calves) + cramp-like leg pain + worsens with standing = Varicose Veins.**
- #lesson #varicose-veins #classifier-correct [[differential-vascular]]


<!-- 2026-12-16 20:09:22 [01a28230] -->

<!-- 2026-12-16 [case-107] -->

## Case #107 — Psoriasis (classifier: Skin Infection ✗)
**Symptoms:** Persistent non-healing skin rashes, sudden skin peeling especially on elbows and knees.
**Correct diagnosis:** Psoriasis

### Pattern / Distinguishing clues
- **Non-healing rash + skin peeling on elbows and knees (extensor surfaces)** = classic Psoriasis (plaque type).
- Extensor surface distribution (elbows, knees) is near-pathognomonic for Psoriasis — it preferentially affects these bony prominences.
- **Skin Infection** mislead: non-healing rash overlaps, but Skin Infection typically shows acute signs (warmth, pus/discharge, fever, localized swelling) and lacks the extensor peeling pattern.
- vs **Fungal Infection**: also causes rash + skin discoloration/peeling, but fungal tends toward color change patches and nodular pimples — not the silvery-scale peeling on extensor joints.
- vs **Eczema**: eczema favors flexor surfaces (inner elbow, behind knees) — Psoriasis favors extensor surfaces (outer elbows, front of knees).
- Rule: **Persistent non-healing rash + peeling/scaling localized to elbows and/or knees = Psoriasis over Skin Infection or Fungal Infection.**
- #lesson #psoriasis #classifier-error [[differential-dermatology]]


<!-- 2026-12-16 20:11:34 [01a28232] -->

<!-- 2026-12-16 [case-108] -->

## Case #108 — Impetigo (classifier: Impetigo ✓)
**Symptoms:** Rashes around the nose, large red sores, spreading rash, high fever at night.
**Correct diagnosis:** Impetigo

### Pattern / Distinguishing clues
- **Perinasal rash + large red sores + spreading** = classic Impetigo presentation. The nose/mouth area is the hallmark location.
- Spreading nature reflects Impetigo's high contagiousness (autoinoculation via scratching/touching).
- Nocturnal fever indicates systemic bacterial involvement.
- vs **Psoriasis**: chronic, non-spreading, extensor surface peeling, no fever.
- vs **Fungal Infection**: color-change patches, not large red sores around nose.
- vs **Skin Infection (generic)**: Impetigo is specifically identified by perinasal/perioral red sores with spreading pattern.
- Rule: **Red sores around the nose + spreading rash + fever = Impetigo.**
- #lesson #impetigo #classifier-correct [[differential-dermatology]]


<!-- 2026-12-16 20:13:31 [01a28234] -->

<!-- 2026-12-16 [case-109] -->

## Case #109 — Migraine (classifier: Migraine ✓)
**Symptoms:** Acidity/indigestion, regular headaches, blurred vision, increased hunger, stiff neck, sadness, impatience, visual disruption.
**Correct diagnosis:** Migraine

### Pattern / Distinguishing clues
- **Recurrent headaches + visual disturbances (blurred vision, visual disruption/aura)** = hallmark Migraine features.
- **GI symptoms (acidity, indigestion) + increased hunger** = Migraine prodrome/associated features via gut-brain axis.
- **Mood/behavioral changes (sadness, impatience)** = classic Migraine prodrome — emotional shifts precede or accompany attacks.
- **Stiff neck** can accompany Migraine (cervical muscle tension) — differentiate from meningitis by absence of acute fever/photophobia.
- vs **Hypertension**: headache + blurred vision overlap, but lacks visual aura, GI prodrome, and mood changes.
- vs **Cervical Spondylosis**: stiff neck + headache overlap, but no visual aura, GI symptoms, or mood prodrome.
- Rule: **Recurrent headaches + visual aura/disruption + GI symptoms + mood changes (sadness/impatience) = Migraine.**
- #lesson #migraine #classifier-correct [[differential-neurological]]


<!-- 2026-12-16 20:15:33 [01a28236] -->

<!-- 2026-12-16 [case-110] -->

## Case #110 — Peptic Ulcer Disease (classifier: Peptic Ulcer Disease ✓)
**Symptoms:** Bloating, unease, loss of appetite, weight loss, hematemesis (vomiting blood), melena (tarry black stools).
**Correct diagnosis:** Peptic Ulcer Disease

### Pattern / Distinguishing clues
- **Hematemesis (vomiting blood) + melena (tarry black stools)** = near-pathognomonic for **Peptic Ulcer Disease** with GI bleeding — this combination strongly rules out GERD and most other GI conditions.
- **Loss of appetite + unintentional weight loss** = systemic/chronic GI disease features, common in PUD.
- **Bloating + unease (epigastric discomfort)** = classic PUD dyspeptic symptoms.
- vs **GERD**: GERD does NOT typically cause hematemesis or melena; heartburn/regurgitation dominate instead.
- vs **Gastritis**: similar presentation but hematemesis + melena together indicate ulceration with bleeding, pointing to PUD specifically.
- Rule: **GI bleeding signs (vomiting blood + tarry black stools) + bloating + appetite/weight loss = Peptic Ulcer Disease.**
- #lesson #peptic-ulcer-disease #classifier-correct [[differential-GI]]


<!-- 2026-12-16 20:17:32 [01a28238] -->

<!-- 2026-12-16 [case-111] -->

## Case #111 — Impetigo (classifier: Impetigo ✓)
**Symptoms:** High fever, rash on face/neck/arms, painful red lesions.
**Correct diagnosis:** Impetigo

### Pattern / Distinguishing clues
- **Painful red lesions on face, neck, and arms** = classic Impetigo distribution — favors exposed facial and upper body skin.
- **High fever** = systemic bacterial involvement (commonly Staph aureus or Strep pyogenes).
- **Multi-site facial/neck/arm spread** = Impetigo's characteristic autoinoculation and contagious spreading.
- vs **Chickenpox**: vesicular/itchy rash with trunk predominance — not painful red lesions limited to face/neck/arms.
- vs **Cellulitis**: deeper localized infection, not multi-site spreading surface lesions on face/neck/arms.
- vs **Rosacea**: facial redness/lesions but no fever, no spreading to neck/arms.
- Rule: **Painful red lesions on face + neck + arms + high fever = Impetigo.**
- #lesson #impetigo #classifier-correct [[differential-dermatology]]


<!-- 2026-12-16 20:19:33 [01a28239] -->

<!-- 2026-12-16 [case-112] -->

## Case #112 — Typhoid vs Gastritis (classifier error: predicted Gastritis)
**Symptoms:** Nausea, vomiting, inability to eat, complete loss of appetite, weakness/fatigue.
**Correct diagnosis:** Typhoid

### Pattern / Distinguishing clues
- **Complete loss of appetite + significant systemic weakness** = key markers of **Typhoid** (systemic Salmonella typhi infection) — not typical of localized Gastritis.
- **Nausea + vomiting + anorexia** are shared between Typhoid and Gastritis, so these alone are insufficient to distinguish; look for **degree of systemic involvement**.
- Typhoid is a **systemic febrile illness**: profound malaise, weakness, and total anorexia dominate; GI symptoms are part of a bigger picture.
- **Gastritis** is a localized mucosal inflammation: **epigastric burning/pain** is the hallmark, nausea/vomiting are secondary, and **weakness is mild or absent**.
- Rule: **Nausea + vomiting + COMPLETE appetite loss + notable weakness (no prominent epigastric burning) = Typhoid, not Gastritis.**
- vs **Gastritis**: prominent epigastric pain/burning; partial appetite loss; mild systemic effects.
- vs **PUD**: epigastric pain ± GI bleeding; systemic weakness less defining.
- #lesson #typhoid #gastritis #classifier-error [[differential-GI]]


<!-- 2026-12-16 20:21:27 [01a2823b] -->

<!-- 2026-12-16 [case-113] -->

## Case #113 — Varicose Veins (classifier correct)
**Symptoms:** Protruding/bulging veins in calves, overweight.
**Correct diagnosis:** Varicose Veins

### Pattern / Distinguishing clues
- **Visibly protruding/bulging veins in calves** = defining sign of Varicose Veins — incompetent venous valves cause blood to pool, distending superficial veins.
- **Obesity** = classic risk factor; increased abdominal pressure hampers venous return from legs, worsening valve incompetence.
- Rule: **Bulging/protruding calf veins + overweight = Varicose Veins.**
- vs **DVT**: deep vein clot — calf pain, swelling, warmth, redness; veins NOT visibly protruding on surface.
- vs **Peripheral Artery Disease**: arterial insufficiency — claudication, cold limbs, absent pulses; no visible vein protrusion.
- #lesson #varicose-veins #classifier-correct [[differential-vascular]]


<!-- 2026-12-16 20:23:29 [01a2823d] -->

<!-- 2026-12-16 [case-114] -->

## Case #114 — Typhoid (classifier correct)
**Symptoms:** High fever, headache, sleep disturbance, constant abdominal pain, functional impairment.
**Correct diagnosis:** Typhoid

### Pattern / Distinguishing clues
- **High fever + headache + constant abdominal pain** = classic Typhoid presentation (systemic Salmonella typhi).
- **Constant/diffuse belly pain** (not localized epigastric burning) reflects systemic infection, not mucosal GI pathology.
- **Fever severe enough to disrupt sleep** = strong pointer to systemic febrile illness (Typhoid) over localized GI conditions.
- Rule: **High fever + headache + constant abdominal pain + significant functional impairment = Typhoid.**
- vs **Gastritis**: prominent epigastric burning; fever mild or absent; headache uncommon.
- vs **PUD**: epigastric pain ± bleeding; systemic fever/headache not defining features.
- vs **Malaria**: fever + headache overlap but abdominal pain not prominent; cyclical fever pattern.
- #lesson #typhoid #classifier-correct [[differential-GI]]


<!-- 2026-12-16 20:25:51 [01a2823f] -->

<!-- 2026-12-16 [case-115] -->

## Case #115 — GERD (classifier correct)
**Symptoms:** Periodic tingling in throat, bad breath, bad taste in mouth, difficulty swallowing meals.
**Correct diagnosis:** Gastroesophageal reflux disease (GERD)

### Pattern / Distinguishing clues
- **Throat tingling + bad/sour taste in mouth + bad breath** = hallmarks of acid reflux reaching the oropharynx (GERD).
- **Difficulty swallowing (dysphagia)** in GERD context = caused by esophageal irritation/inflammation from repeated acid exposure; also can reflect esophageal spasm triggered by reflux.
- **Periodic/episodic** nature is typical for GERD — triggered by meals, posture, or specific foods.
- Rule: **Throat tingling/irritation + bad taste + halitosis + meal-related dysphagia (no prominent chest burning) = GERD.**
- vs **Peptic Ulcer Disease (PUD)**: epigastric pressure/fullness; dysphagia not typical; bad taste/throat tingling less prominent.
- vs **Pharyngitis/Tonsillitis**: sore throat, fever, odynophagia; bad breath possible but no acid taste; not meal-triggered.
- vs **Esophageal Cancer**: progressive dysphagia (solids → liquids), weight loss, older patients; not episodic.
- #lesson #GERD #classifier-correct [[differential-GI]]


<!-- 2026-12-16 20:28:08 [01a28241] -->

<!-- 2026-12-16 [case-116] -->

## Case #116 — Chicken Pox vs Dengue (classifier error)
**Symptoms:** Red spots on arms and legs, intense itching disrupting sleep, severe headaches, mild fever.
**Correct diagnosis:** Chicken Pox
**Classifier error:** Predicted Dengue

### Pattern / Distinguishing clues
- **Intensely itchy rash** = key differentiator for Chicken Pox; pruritus so severe it disrupts sleep is a hallmark of Varicella-zoster rash (vesicular, itchy).
- **Mild fever** in Chicken Pox vs **high, sudden-onset fever** in Dengue — fever severity matters.
- **Dengue rash** is typically petechial or maculopapular, **minimally itchy or non-itchy**; accompanied by severe myalgia/bone pain ("breakbone fever"), retro-orbital headache, and high fever.
- **Chicken Pox rash** progression: red spots → vesicles → crusts; found on trunk/limbs/face; severely itchy.
- Rule: **Itchy red spots + sleep-disrupting pruritus + mild fever = Chicken Pox.**
- Rule: **High fever + retro-orbital headache + bone/muscle pain + non-itchy rash = Dengue.**
- vs **Measles**: rash descends from face; cough, coryza, conjunctivitis; Koplik spots; not vesicular.
- vs **Urticaria**: itchy wheals but no fever/systemic illness.
- #lesson #chicken-pox #dengue #classifier-error [[differential-rash]]


<!-- 2026-12-16 20:30:44 [01a28244] -->

<!-- 2026-12-16 [case-117] -->

## Case #117 — Dimorphic Hemorrhoids (classifier correct)
**Symptoms:** Painful defecation, blood in stool, perianal pain and irritation.
**Correct diagnosis:** Dimorphic Hemorrhoids

### Pattern / Distinguishing clues
- **Painful defecation + rectal bleeding + perianal pain/irritation** = classic triad of Dimorphic (mixed internal + external) Hemorrhoids.
- **Internal hemorrhoids** → rectal bleeding (bright red), usually painless unless prolapsed/thrombosed.
- **External hemorrhoids** → perianal pain, irritation, discomfort; somatic innervation makes them painful.
- "Dimorphic" = both internal AND external components present simultaneously; explains the full symptom picture.
- Rule: **Painful defecation + bright rectal bleeding + perianal pain/irritation (no systemic symptoms) = Dimorphic Hemorrhoids.**
- vs **Anal Fissure**: sharp/tearing pain during defecation; bright blood; typically no perianal mass or external hemorrhoid irritation.
- vs **Colorectal Cancer**: dark/altered blood, weight loss, prolonged change in bowel habits; older patients.
- vs **Rectal Prolapse**: visible tissue protrusion, mucus discharge.
- #lesson #dimorphic-hemorrhoids #classifier-correct [[differential-anorectal]]


<!-- 2026-12-16 20:33:08 [01a28246] -->

<!-- 2026-12-16 [case-118] -->

## Case #118 — Common Cold (classifier correct)
**Symptoms:** Cough, cold, sinus congestion, facial pressure/strain, productive cough (phlegm), chest pain, loss of smell (anosmia), muscle aches.
**Correct diagnosis:** Common Cold

### Pattern / Distinguishing clues
- **Sinus congestion + facial pressure + productive cough + anosmia + myalgia** = classic Common Cold presentation (rhinovirus or similar upper respiratory virus).
- **Anosmia (loss of smell)** = caused by nasal mucosal inflammation/congestion; hallmark of Common Cold and COVID-19 — context of other symptoms distinguishes.
- **Productive cough with chest discomfort** = mucus draining into airways (post-nasal drip); chest discomfort from coughing strain, not pneumonia.
- **Facial pressure/strain** = sinus involvement; sinusitis-like symptoms are common in heavy colds.
- **Myalgia** = systemic inflammatory response; also seen in flu, but flu myalgia is typically much more severe and abrupt.
- Rule: **Gradual-onset congestion + sinus pressure + productive cough + anosmia + mild myalgia = Common Cold.**
- vs **Influenza (Flu)**: sudden high fever, severe debilitating myalgia ("can't get out of bed"), chills, dry cough; systemic symptoms dominate over nasal ones.
- vs **COVID-19**: anosmia is prominent; may have fever, fatigue, dyspnea; epidemiological context matters.
- vs **Sinusitis (bacterial)**: facial pain/pressure persists >10 days or worsens after initial improvement; purulent nasal discharge; fever.
- vs **Pneumonia**: high fever, productive cough, true chest pain (pleuritic), dyspnea; systemic illness; abnormal breath sounds.
- #lesson #common-cold #classifier-correct [[differential-respiratory]]


<!-- 2026-12-16 20:35:40 [01a28248] -->

<!-- 2026-12-16 [case-119] -->

## Case #119 — Fungal Infection (classifier correct)
**Symptoms:** Red blotches all over body, intense itching (pruritus), patches with skin discoloration (altered complexion), lumps/bumps on skin.
**Correct diagnosis:** Fungal Infection

### Pattern / Distinguishing clues
- **Red blotchy rash + severe pruritus + skin discoloration patches + skin bumps** = Fungal Infection.
- **Skin discoloration (dyschromia)** = key differentiator; fungal infections like Tinea versicolor cause hypo- or hyperpigmented patches distinct from surrounding skin.
- **Lumps/bumps** = inflammatory papules from fungal invasion; also seen in Malassezia folliculitis.
- **Widespread/diffuse rash** = disseminated or multi-site fungal involvement.
- Rule: **Pruritic red rash + altered skin complexion patches + bumps = Fungal Infection.**
- vs **Allergic Rash/Urticaria**: transient wheals, no discoloration, allergen trigger, rapid resolution.
- vs **Chicken Pox**: fluid-filled vesicles in crops, fever, centripetal distribution, no discoloration.
- vs **Psoriasis**: silvery scaly plaques, well-demarcated, chronic, no dyschromia hallmark.
- vs **Eczema**: dry scaly flexural patches, chronic, no skin discoloration pattern.
- #lesson #fungal-infection #classifier-correct [[differential-rash]] [[differential-skin]]


<!-- 2026-12-16 20:37:52 [01a2824a] -->

<!-- 2026-12-16 [case-120] -->

## Case #120 — Urinary Tract Infection (classifier correct)
**Symptoms:** Hematuria, low body temperature, persistent headaches, urinary urgency, lower back pain.
**Correct diagnosis:** Urinary Tract Infection

### Pattern / Distinguishing clues
- **Hematuria + urinary urgency + lower back pain** = core UTI presentation; lower back pain signals upper tract involvement (pyelonephritis/ascending UTI).
- **Low body temperature** = UTI does not always cause fever; hypothermia/subnormal temp can occur, especially in vulnerable patients.
- **Headaches** = systemic toxemia from bacterial infection spreading systemically.
- Rule: **Hematuria + strong urinary urgency + lower back pain ± systemic symptoms = UTI (ascending or pyelonephritis).**
- vs **Kidney Stones**: severe colicky flank/groin pain, hematuria, no urgency or systemic signs.
- vs **Bladder Cancer**: painless hematuria, chronic, older patient, no urgency or fever.
- vs **Prostatitis**: pelvic/perineal pain, obstructive voiding symptoms, fever; male patients.
- #lesson #urinary-tract-infection #classifier-correct [[differential-urinary]]


<!-- 2026-12-16 20:40:06 [01a2824c] -->

<!-- 2026-12-16 [case-121] -->

## Case #121 — Common Cold (classifier correct)
**Symptoms:** Red/runny eyes, sinus tightness/congestion, breathing difficulties, fatigue, throat mucus, inflamed lymph nodes.
**Correct diagnosis:** Common Cold

### Pattern / Distinguishing clues
- **Red/runny eyes + sinus congestion + throat mucus + reactive lymphadenopathy + fatigue** = hallmark upper respiratory viral infection (Common Cold).
- **Viral conjunctivitis** (red runny eyes) is a common Cold accompaniment, especially with adenovirus/rhinovirus.
- **Sinus tightness** = mucosal congestion/rhinosinusitis; **throat mucus** = post-nasal drip.
- **Inflamed lymph nodes** = reactive cervical lymphadenopathy from immune response to viral infection.
- **Breathing difficulty** = nasal obstruction, not lower airway disease.
- Rule: **Upper respiratory symptoms (runny eyes, sinus congestion, throat mucus) + lymphadenopathy + fatigue, NO high fever/severe myalgia = Common Cold.**
- vs **Influenza**: abrupt high fever, severe myalgia, headache, systemic prostration; less nasal/eye involvement.
- vs **Allergic Rhinitis**: watery eyes + sneezing + nasal congestion, NO lymphadenopathy or fatigue; allergen-triggered.
- vs **Bacterial Sinusitis**: persistent purulent discharge, severe facial pain/pressure, fever; follows cold.
- vs **COVID-19**: anosmia, fever, cough, more systemic; variable presentation.
- vs **Strep Throat**: severe sore throat, tonsillar exudate, high fever, lymphadenopathy; no conjunctivitis or sinus symptoms.
- #lesson #common-cold #classifier-correct [[differential-respiratory]] [[differential-upper-respiratory]]


<!-- 2026-12-16 20:42:12 [01a2824e] -->

<!-- 2026-12-16 [case-122] -->

## Case #122 — Peptic Ulcer Disease vs Colorectal Cancer (classifier error)
**Symptoms:** Bloody stools, iron loss, blood loss, anaemia, general weakness.
**Correct diagnosis:** Peptic Ulcer Disease
**Classifier error:** Predicted Colorectal Cancer

### Pattern / Distinguishing clues
- **Bloody stools + iron-deficiency anaemia + weakness** are shared between PUD and Colorectal Cancer — this is a key confusion pair.
- **PUD bleeding** tends to cause **melena** (dark/tarry stools from upper GI bleeding) or hematemesis; blood loss leads to iron-deficiency anaemia and weakness.
- **Colorectal Cancer** more commonly causes **bright red blood per rectum** (lower GI), change in bowel habits, weight loss, and a palpable mass; anaemia may be occult/chronic.
- Key differentiator: **PUD is an upper GI source** — look for associated epigastric pain/pressure, history of NSAID/H. pylori, nausea; **no mention of bowel habit change, weight loss, or rectal mass**.
- Weakness + anaemia alone are **non-specific**; context of GI bleeding without lower GI red flags tips toward PUD.
- Rule: **GI bleeding + iron-deficiency anaemia + weakness, WITHOUT change in bowel habits / weight loss / rectal symptoms = favour PUD over Colorectal Cancer.**
- vs **Colorectal Cancer**: bright rectal bleeding, altered bowel habits (constipation/diarrhea), weight loss, older age, possible palpable mass; anaemia often occult/chronic.
- vs **Inflammatory Bowel Disease**: bloody diarrhea, cramping, chronic relapsing course, younger patients.
- vs **Gastric Cancer**: upper GI bleeding, weight loss, early satiety, epigastric mass; older patient.
- #lesson #peptic-ulcer-disease #colorectal-cancer #classifier-error [[differential-GI]]


<!-- 2026-12-16 20:44:32 [01a28250] -->

<!-- 2026-12-16 [case-123] -->

## Case #123 — Migraine vs Hyperparathyroidism (classifier error)
**Symptoms:** Acid reflux, indigestion, frequent headaches, distorted vision, excessive hunger, sore neck, depression, irritability, visual disturbance.
**Correct diagnosis:** Migraine
**Classifier error:** Predicted Hyperparathyroidism

### Pattern / Distinguishing clues
- **Headaches + visual disturbance/distorted vision + neck soreness + mood changes (depression, irritability)** = classic **Migraine** constellation.
- **Visual disturbances** (aura: scotoma, zig-zag lines, blurred/distorted vision) are a hallmark of **Migraine with aura** — a key differentiator.
- **Neck soreness** = common in migraine; cervical muscle tension accompanies attacks.
- **Nausea-adjacent GI symptoms** (acid reflux, indigestion) = frequently co-occur with migraine due to autonomic dysregulation during attacks.
- **Excessive hunger** = can be a migraine prodrome symptom (food craving before headache onset).
- **Depression/irritability** = well-known migraine prodrome/postdrome symptoms; also comorbid with migraine disorder.
- **Hyperparathyroidism** presents with hypercalcemia symptoms: "bones, stones, groans, moans" — bone pain, kidney stones, GI upset (nausea, constipation, peptic ulcer), fatigue, muscle weakness, polyuria/polydipsia, confusion; NO visual aura or typical headache pattern.
- The GI overlap (indigestion, acid reflux) may have confused the classifier toward Hyperparathyroidism, but the **visual disturbance + headache + neck pain + mood/neurological symptoms** firmly point to Migraine.
- Rule: **Recurrent headache + visual aura/disturbance + neck soreness + GI upset + mood changes (irritability/depression) = Migraine, NOT Hyperparathyroidism.**
- vs **Hyperparathyroidism**: hypercalcemia → bone pain, kidney stones, constipation, polyuria, weakness, confusion; no headache/visual aura.
- vs **Tension Headache**: bilateral pressure/tightness, no aura, no nausea/vomiting, no photophobia.
- vs **Cluster Headache**: severe unilateral periorbital pain, autonomic features (tearing, rhinorrhea), short duration, no aura.
- vs **Meningitis**: severe headache, neck stiffness (rigid), photophobia, fever — neck is stiff/painful not just sore.
- #lesson #migraine #hyperparathyroidism #classifier-error [[differential-neurological]] [[differential-headache]]


<!-- 2026-12-16 20:46:51 [01a28252] -->

## Case #124 — Common Cold vs Influenza
**Symptoms:** Incessant sneezing, chills, weakness/exhaustion, persistent cough, high temperature.
**Correct diagnosis:** Common Cold
**Classifier error:** Predicted Influenza

### Pattern / Distinguishing clues
- **Incessant/prominent sneezing** is the single strongest anchor for **Common Cold** over Influenza — sneezing is rare/mild in Flu.
- **Common Cold**: gradual onset, nasal symptoms dominate (sneezing, runny nose, congestion), milder systemic illness, low-grade fever more typical.
- **Influenza**: abrupt/sudden onset, HIGH fever, severe myalgia/body aches, headache, dry cough, profound fatigue/prostration; sneezing uncommon.
- High fever + chills + exhaustion can appear in both; **sneezing prominence resolves the tie in favour of Common Cold**.
- Rule: **Prominent sneezing + cold symptoms = Common Cold; sudden onset + severe body aches + high fever + no prominent sneezing = Influenza.**
- #lesson #common-cold #influenza #classifier-error [[differential-respiratory]] [[differential-upper-respiratory]]


<!-- 2026-12-16 20:49:14 [01a28255] -->

<!-- 2026-12-16 — Case #125 -->
## Case #125 — Acne (correct)
**Symptoms:** Skin rash, pus-filled pimples, blackheads, skin scarring.
**Correct diagnosis:** Acne

### Pattern / Distinguishing clues
- **Pustules + comedones (blackheads/whiteheads) + scarring = Acne.**
- **Comedones are pathognomonic** of acne; their presence alone strongly anchors the diagnosis.
- vs **Rosacea**: facial redness/flushing, papules/pustules but NO comedones; triggered by heat/alcohol/spicy food.
- vs **Folliculitis**: pus-filled hair follicle bumps, but no comedones; often post-shaving or bacterial/fungal.
- vs **Chickenpox**: widespread vesicles (fluid-filled, not pus-filled pustules), fever, itching; not comedones.
- Rule: **Blackheads/comedones + pustules on skin = Acne.**
- #lesson #acne [[differential-dermatological]]


<!-- 2026-12-16 20:51:36 [01a28257] -->

<!-- 2026-12-16 — Case #126 -->
## Case #126 — Varicose Veins (correct)
**Symptoms:** Overweight, swollen legs, visibly enlarged/prominent blood vessels, progressive worsening swelling.
**Correct diagnosis:** Varicose Veins

### Pattern / Distinguishing clues
- **Visibly enlarged/prominent leg veins + leg swelling + obesity = Varicose Veins.**
- **Obesity** is a major risk factor — increased intra-abdominal pressure impairs venous return.
- **Progressive worsening** is characteristic; varicose veins worsen over time due to chronic venous insufficiency.
- vs **Deep Vein Thrombosis (DVT)**: leg swelling + pain/tenderness + redness/warmth; veins not visibly bulging on surface; acute onset; risk factors include immobility, clotting disorders.
- vs **Lymphoedema**: pitting/non-pitting leg swelling but NO visible dilated veins; often asymmetric; skin changes (thickening).
- vs **Cellulitis**: leg swelling + redness + warmth + tenderness + fever; infectious, not vascular.
- Rule: **Visibly prominent/bulging leg veins + swelling + obesity/prolonged standing history = Varicose Veins.**
- #lesson #varicose-veins #classifier-correct [[differential-vascular]] [[differential-leg-swelling]]


<!-- 2026-12-16 20:54:08 [01a28259] -->

<!-- 2026-12-16 — Case #127 -->
## Case #127 — Dimorphic Hemorrhoids (correct)
**Symptoms:** Constipation, painful defecation, anal/perianal pain, bloody stool, anal irritation.
**Correct diagnosis:** Dimorphic Hemorrhoids

### Pattern / Distinguishing clues
- **Constipation + painful defecation + anal pain + rectal bleeding + perianal irritation = Dimorphic Hemorrhoids.**
- "Dimorphic" = both internal and external hemorrhoids present simultaneously.
- Constipation/straining → increased anorectal venous pressure → hemorrhoid engorgement and prolapse.
- vs **Anal Fissure**: sharp/tearing pain during defecation + bright rectal bleeding + visible midline tear; less perianal swelling/irritation; often NO prominent perianal mass.
- vs **Rectal Prolapse**: visible tissue protrusion from anus, mucus discharge, bleeding; sensation of something coming out.
- vs **Colorectal Cancer**: rectal bleeding + altered bowel habits + weight loss; older patient; no acute focal anal pain.
- vs **Proctitis**: rectal bleeding + urgency + mucus discharge; associated with IBD or infection; less straining-related.
- Rule: **Constipation + straining + anal/perianal pain + rectal bleeding + irritation = Hemorrhoids (dimorphic if internal+external features).**
- #lesson #dimorphic-hemorrhoids [[differential-anorectal]] [[differential-rectal-bleeding]]


<!-- 2026-12-16 21:47:57 [01a2828a] -->

<!-- 2026-12-16 — Case #128 -->
## Case #128 — Hypertension (correct)
**Symptoms:** Poor balance, headache, chest pain, dizziness, poor attention/focus.
**Correct diagnosis:** Hypertension

### Pattern / Distinguishing clues
- **Headache + dizziness + chest pain + balance problems + cognitive difficulty = Hypertension.**
- Hypertension causes multi-system symptoms via vascular strain: cerebral (headache, dizziness, balance, cognition) and cardiac (chest pain).
- Cognitive/attention deficits reflect cerebrovascular effects of elevated blood pressure.
- vs **Cervical Spondylosis**: neck pain + balance/dizziness + limb stiffness; NO chest pain or cognitive symptoms.
- vs **Migraine**: headache + dizziness, unilateral/throbbing, photophobia, nausea; no chest pain or balance issues.
- vs **Anxiety/Panic Disorder**: chest pain + dizziness + poor concentration; no balance disturbance; situational.
- Rule: **Headache + dizziness + chest pain + cognitive symptoms ± balance = Hypertension.**
- #lesson #hypertension [[differential-cardiovascular]] [[differential-dizziness]]


<!-- 2026-12-16 21:50:10 [01a2828c] -->

<!-- 2026-12-16 — Case #129 -->
## Case #129 — Drug Reaction vs Anxiety Disorder (classifier error)
**Symptoms:** Severe nausea, chest discomfort/aching, nervousness, shivering.
**Correct diagnosis:** Drug Reaction
**Classifier error:** Predicted Anxiety Disorder

### Pattern / Distinguishing clues
- **Shivering/tremors** is the key differentiator: present in Drug Reaction, NOT typical of Anxiety Disorder.
- Severe nausea in drug reactions reflects direct GI or CNS pharmacological effects; anxiety nausea is milder/secondary.
- Nervousness in drug reactions is a physiological side effect, not a primary psychiatric symptom.
- vs **Anxiety Disorder**: nervousness + chest discomfort + nausea; but no shivering/tremors; psychological triggers present.
- vs **Panic Attack**: chest pain + nausea + fear; episodic; no shivering.
- Rule: **Nausea + chest discomfort + nervousness + SHIVERING = Drug Reaction** (shivering rules out pure anxiety).
- #lesson #drug-reaction #anxiety-disorder [[differential-nausea]] [[differential-cardiovascular]]


<!-- 2026-12-16 21:52:42 [01a2828f] -->

<!-- 2026-12-16 — Case #130 -->
## Case #130 — Impetigo (classifier correct)
**Symptoms:** Rash around nose and lips, large red painful lesions, yellow rust-colored fluid.
**Correct diagnosis:** Impetigo

### Pattern / Distinguishing clues
- **Perioral/perinasal location + large red painful lesions + honey/rust-yellow fluid discharge = Impetigo.**
- Honey- or rust-colored crusting/discharge is **pathognomonic** for impetigo (bacterial skin infection, Staph/Strep).
- Large bullous lesions → bullous impetigo (S. aureus); smaller crusted lesions → non-bullous (Streptococcal).
- vs **Herpes Simplex**: perioral vesicles with clear fluid → honey crust later, but prodromal tingling; smaller grouped vesicles; NOT rust-yellow.
- vs **Contact Dermatitis**: perioral rash, serous/clear oozing, allergen/irritant trigger; no rust-colored discharge.
- vs **Cellulitis**: diffuse red painful skin, no vesicles/bullae or honey-colored crust.
- Rule: **Perioral/perinasal painful red lesions + YELLOW/RUST-COLORED fluid = Impetigo.**
- #lesson #impetigo [[differential-skin]] [[differential-rash]]


<!-- 2026-12-16 21:54:59 [01a28291] -->

<!-- 2026-12-16 — Case #131 -->
## Case #131 — Allergy (classifier: Common Cold ✗)
**Symptoms:** Loss of appetite, difficulty swallowing, sore throat, runny nose.
**Correct diagnosis:** Allergy
**Classifier error:** Predicted Common Cold

### Pattern / Distinguishing clues
- **Loss of appetite + difficulty swallowing + sore throat + runny nose = Allergy** (not Common Cold).
- **Difficulty swallowing (dysphagia)** is a key pointer toward allergy — swelling/inflammation of the throat from allergic response (allergic pharyngitis/edema) can impair swallowing. This is NOT typical of a common cold.
- **Loss of appetite** is more prominent in allergy (due to altered smell/taste from nasal congestion + throat discomfort) but can overlap; still, combined with dysphagia it tilts toward allergy.
- vs **Common Cold**: runny nose + sore throat are shared, but common cold typically also includes **sneezing, mild fever, nasal congestion, body aches**; dysphagia and significant loss of appetite are NOT hallmarks of a cold.
- vs **Strep Throat**: sore throat + difficulty swallowing, but usually with fever, tonsillar exudate, no runny nose.
- vs **Allergic Rhinitis**: runny nose is classic, but sore throat + dysphagia suggest a broader allergic reaction (allergic pharyngitis).
- Rule: **Sore throat + runny nose + DIFFICULTY SWALLOWING + loss of appetite = Allergy** (dysphagia distinguishes from common cold).
- #lesson #allergy #common-cold [[differential-ENT]] [[differential-throat]]


<!-- 2026-12-16 21:57:24 [01a28293] -->

<!-- 2026-12-16 — Case #132 -->
## Case #132 — Urinary Tract Infection (classifier: UTI ✓)
**Symptoms:** Dark/bloody urine, foul-smelling urine, temperature fluctuations, insomnia (due to temperature changes).
**Correct diagnosis:** Urinary Tract Infection
**Classifier answer:** Urinary Tract Infection ✓

### Pattern / Distinguishing clues
- **Dark urine + bloody urine (hematuria) + foul/strong-smelling urine = classic UTI triad.**
- **Temperature fluctuations** (chills/fever) indicate systemic involvement — may suggest ascending UTI (pyelonephritis) or early sepsis.
- **Insomnia due to temperature fluctuations** (night sweats/chills) supports UTI with fever/chills.
- vs **Kidney Stones**: hematuria + flank pain, but urine odor is not foul; no fever unless complicated by infection.
- vs **Pyelonephritis**: overlapping — UTI + fever + flank pain; pyelonephritis is an upper UTI; this case may represent early pyelonephritis.
- vs **Bladder Cancer**: hematuria + dark urine, but no foul smell, no fever; chronic/painless hematuria.
- Rule: **Dark/bloody urine + FOUL smell + temperature fluctuations/fever = UTI** (foul odor + systemic symptoms distinguish from other causes of hematuria).
- #lesson #urinary-tract-infection #hematuria [[differential-urinary]] [[differential-fever]]


<!-- 2026-12-16 22:02:30 [01a28298] -->

<!-- 2026-12-16 — Case #133 -->
## Case #133 — Impetigo (classifier: no answer ✗)
**Symptoms:** Minor rash near nose (started a few days ago), burning sensation, redness of skin; patient suspects infection.
**Correct diagnosis:** Impetigo
**Classifier answer:** (no answer) ✗

### Pattern / Distinguishing clues
- **Perinasal rash** (near nose) is a classic anatomical location for impetigo.
- **Burning sensation + redness** = early/mild impetigo presentation — may precede the hallmark honey-colored crusting.
- Key insight: impetigo can present **early without obvious discharge** — rash + burning near nose/mouth alone should raise impetigo suspicion.
- vs **Herpes Simplex (cold sores)**: perioral/perinasal, burning — but typically shows vesicles; tingling prodrome; recurrent.
- vs **Contact Dermatitis**: redness + rash, but no burning infection feel; triggered by irritant/allergen; no perinasal predilection.
- vs **Rosacea**: facial redness, but chronic, no burning infection; affects cheeks/nose broadly.
- Rule: **Perinasal/perioral rash + BURNING + redness (even without crusting/discharge) = suspect Impetigo** — especially if patient describes it as an infection.
- #lesson #impetigo #classifier-error [[differential-skin]] [[differential-rash]]


<!-- 2026-12-16 22:04:43 [01a2829a] -->

<!-- 2026-12-16 — Case #134 -->
## Case #134 — Pneumonia (classifier: Pneumonia ✓)
**Symptoms:** High fever, difficulty breathing, profuse sweating, chills, fatigue, tachycardia, brownish phlegm.
**Correct diagnosis:** Pneumonia
**Classifier answer:** Pneumonia ✓

### Pattern / Distinguishing clues
- **Brownish/rust-colored productive sputum** is the hallmark differentiator — classic for lobar pneumonia (S. pneumoniae).
- **Dyspnea + tachycardia** = respiratory and cardiovascular compromise from lung consolidation.
- High fever + chills + diaphoresis = significant systemic infection.
- vs **Bronchitis**: cough + fever, but no dyspnea, no rust sputum, no tachycardia.
- vs **Influenza**: fever + chills + fatigue, but dry cough; no dyspnea; no colored sputum.
- vs **Pulmonary Embolism**: dyspnea + tachycardia, but hemoptysis (bright red), no high fever.
- vs **Tuberculosis**: productive cough + fever + night sweats, but chronic onset; sputum may be blood-streaked; weight loss.
- Rule: **High fever + dyspnea + tachycardia + BROWNISH/RUST-COLORED sputum = Pneumonia.**
- #lesson #pneumonia #classifier-correct [[differential-respiratory]] [[differential-fever]]


<!-- 2026-12-16 22:07:00 [01a2829c] -->

<!-- 2026-12-16 — Case #135 -->
## Case #135 — Fungal Infection (classifier: Eczema ✗)
**Symptoms:** Persistent skin itching, rough/red skin (occasional), small pimple-like bumps (tiny balls), discolored patches (different color from surrounding skin), severe irritation and itching.
**Correct diagnosis:** Fungal Infection
**Classifier answer:** Eczema ✗

### Pattern / Distinguishing clues
- **Discolored patches** (hypopigmented or hyperpigmented spots distinct from surrounding skin) are a strong pointer toward **Fungal Infection** (e.g., tinea versicolor, ringworm) — NOT typical of eczema.
- **Small ball-like bumps** (papules/pustules) in a patchy distribution = fungal presentation; eczema more commonly causes vesicles and weeping, not discrete ball-like bumps.
- **Rough + red + itchy skin** is shared between fungal infection and eczema — the **color-changing patches** are the key differentiator.
- Eczema typically presents with dry, scaly, inflamed patches; chronic lichenification; often atopic history (asthma, allergies); NO color-change patches.
- vs **Eczema**: dry/scaly inflamed skin, vesicles, weeping — but NO discolored patches; no ball-like bumps.
- vs **Psoriasis**: silvery scaly plaques on extensor surfaces; well-demarcated; no discolored patches typical.
- vs **Contact Dermatitis**: redness + itching at irritant site; no discolored patches; no bumps.
- Rule: **Itchy rough/red skin + SMALL BALL-LIKE BUMPS + DISCOLORED PATCHES = Fungal Infection** (not Eczema).
- #lesson #fungal-infection #eczema #classifier-error [[differential-skin]] [[differential-rash]]


<!-- 2026-12-16 22:10:55 [01a2829f] -->

<!-- 2026-12-16 — Case #137 -->
## Case #137 — Impetigo (classifier: Impetigo ✓)
**Symptoms:** High fever, sores around nose, rashes on different body parts, severe sores, general unease.
**Correct diagnosis:** Impetigo
**Classifier answer:** Impetigo ✓

### Pattern / Distinguishing clues
- **Perinasal sores** remain the most reliable localization clue for Impetigo.
- **Body-wide rashes + sores around nose + high fever** = Impetigo (systemic spread, possibly bullous form).
- High fever indicates significant bacterial load (Staph/Strep); general unease reflects systemic involvement.
- vs **Chickenpox**: body-wide rash + fever, but lesions are vesicular/itchy and start on trunk; no perinasal predilection.
- vs **Fungal Infection**: rashes + discolored patches + bumps, but no perinasal sores; no high fever.
- vs **Measles**: fever + rash, but rash starts on face/neck and spreads downward; Koplik spots in mouth; no perinasal sores.
- Rule: **High fever + SORES/LESIONS AROUND NOSE + body rashes = Impetigo.**
- #lesson #impetigo #classifier-correct [[differential-skin]] [[differential-rash]] [[differential-fever]]


<!-- 2026-12-16 22:13:11 [01a282a1] -->

<!-- 2026-12-16 — Case #138 -->
## Case #138 — Malaria (classifier: Malaria ✓)
**Symptoms:** Severe body itchiness, chills, vomiting, high fever, profuse sweating, nausea, headache, excruciating muscle pain.
**Correct diagnosis:** Malaria

### Pattern / Distinguishing clues
- Classic triad: **HIGH FEVER + CHILLS + PROFUSE SWEATING** — the most reliable Malaria signature.
- Supporting features: severe headache, myalgia, nausea/vomiting, body itchiness.
- vs **Influenza**: fever + chills + myalgia, but NO profuse sweating; no vomiting; milder itchiness.
- vs **Typhoid**: fever + vomiting + headache, but no chills/rigors; no sweating; rose spots on abdomen.
- vs **Dengue**: fever + severe headache + myalgia, but NO chills; NO sweating; retro-orbital pain + rash.
- Rule: **High fever + CHILLS + PROFUSE SWEATING + headache + myalgia + nausea/vomiting = Malaria.**
- #lesson #malaria [[differential-fever]] [[differential-systemic]]


<!-- 2026-12-16 22:16:32 [01a282a5] -->

<!-- 2026-12-16 — Case #139 -->
## Case #139 — Typhoid (classifier: Typhoid ✓)
**Symptoms:** High fever (especially at night), mild headache, constipation, diarrhea.
**Correct diagnosis:** Typhoid

### Pattern / Distinguishing clues
- **NOCTURNAL HIGH FEVER** is a strong Typhoid pointer — fever characteristically rises in the evening/night (stepladder pattern).
- **Alternating constipation and diarrhea** is a hallmark GI feature of Typhoid (Salmonella typhi affects the gut).
- Mild headache is a common systemic feature.
- vs **Malaria**: fever + headache, but Malaria has CHILLS + PROFUSE SWEATING + myalgia; no GI alternating constipation/diarrhea.
- vs **Gastroenteritis**: diarrhea + fever, but no nocturnal fever pattern; no constipation alternating with diarrhea.
- vs **Influenza**: fever + headache, but respiratory symptoms dominate; no constipation/diarrhea.
- Rule: **HIGH FEVER (worse at night) + CONSTIPATION + DIARRHEA (alternating) + mild headache = Typhoid.**
- #lesson #typhoid [[differential-fever]] [[differential-GI]] [[differential-systemic]]


<!-- 2026-12-16 22:18:59 [01a282a7] -->

<!-- 2026-12-16 — Case #140 -->
## Case #140 — Gastroesophageal Reflux Disease (classifier: GERD, marked wrong — label mismatch)
**Symptoms:** Burning throat especially after eating, bitter/sour aftertaste, nausea.
**Correct diagnosis:** Gastroesophageal reflux disease

### Pattern / Distinguishing clues
- **POST-PRANDIAL BURNING THROAT** (heartburn) is the defining GERD symptom — acid refluxes up the esophagus after meals.
- **Bitter/sour aftertaste** = acid/bile regurgitation reaching the mouth.
- **Nausea** is a common secondary feature.
- ⚠️ Label note: classifier output "GERD" but correct label is "gastroesophageal reflux disease" — treat as equivalent; output full name to avoid mismatch.
- vs **Peptic Ulcer Disease**: both share sour taste + belching, but PUD centers on **upper abdominal pressure/fullness/epigastric pain**, NOT burning throat.
- vs **Laryngopharyngeal Reflux**: similar mechanism but throat symptoms dominate without classic heartburn.
- Rule: **POST-MEAL BURNING THROAT + BITTER/SOUR AFTERTASTE + nausea = Gastroesophageal reflux disease.**
- #lesson #gerd [[differential-GI]] [[differential-throat]]


<!-- 2026-12-16 22:21:47 [01a282a9] -->

<!-- 2026-12-16 — Case #141 -->
## Case #141 — Chicken Pox (classifier: Eczema ✗)
**Symptoms:** Intense itching all over skin, red inflamed rash.
**Correct diagnosis:** Chicken pox

### Pattern / Distinguishing clues
- Both Chicken pox and Eczema share **intense itching + red rash**, but distribution and progression differ critically.
- **GENERALIZED rash ("all over skin")** = strong pointer to **Chicken pox**, not Eczema.
- **Chicken pox rash** progresses: red macules → papules → **fluid-filled vesicles → crusts**; widespread; fever/malaise in early phase.
- **Eczema rash** is **localized** (flexural areas: elbow creases, behind knees, neck); chronic/recurring; associated with dry skin, atopy; NO vesicle progression; NO systemic fever.
- vs **Measles**: widespread rash + fever, but starts face/hairline and spreads downward; Koplik spots; less vesicular itching.
- vs **Scabies**: intense generalized itch, but rash shows **burrows/tracks** in finger webs and wrists; no vesicle-to-crust progression.
- Rule: **INTENSE ITCHING + RED RASH ALL OVER BODY (generalized) = Chicken pox** (Eczema is localized/chronic, not generalized).
- #lesson #chickenpox #eczema [[differential-skin]] [[differential-rash]] [[differential-itch]]


<!-- 2026-12-16 22:25:49 [01a282ad] -->

<!-- 2026-12-16 — Case #143 -->
## Case #143 — Drug Reaction (classifier: Eczema ✗)
**Symptoms:** Itching all over body, rashes on chest and back, flaky skin, skin marks/post-inflammatory hyperpigmentation.
**Correct diagnosis:** Drug reaction

### Pattern / Distinguishing clues
- **Drug reaction** and **Eczema** both share itching + rash + flaky skin — but key differences exist.
- **Drug reaction rash:** Appears **suddenly** after starting a medication; distribution tends to be **widespread/trunk-dominant** (chest, back); can include **maculopapular eruptions, urticaria, or exfoliative dermatitis**; flaking and skin marks (post-inflammatory changes) are common aftermath.
- **Eczema (Atopic Dermatitis):** Chronic/recurring; rash is **localized to flexural areas** (elbow creases, behind knees, neck); associated with atopy/allergies/asthma; dry skin is baseline feature; NO sudden-onset after medication trigger.
- Key differentiator: **chest + back distribution (truncal)** + **flaky skin leaving marks** = Drug reaction pattern; Eczema is flexural/localized, not primarily truncal.
- "Flaky skin leaving marks" = exfoliation + post-inflammatory hyperpigmentation, more consistent with drug reaction than classic Eczema.
- vs **Chicken Pox:** Also generalized itchy rash, but Chicken Pox progresses through **vesicle → crust** stages; fever/malaise; no flaking-leaves-marks pattern.
- vs **Psoriasis:** Flaky/scaly plaques on trunk possible, but Psoriasis has **silvery scales on erythematous plaques**, chronic; not triggered by drugs (though drugs can exacerbate).
- vs **Eczema:** Localized, flexural, atopic history; NOT primarily chest/back, NOT acute-onset post-medication.
- Rule: **WIDESPREAD ITCHING + TRUNCAL RASH (CHEST/BACK) + FLAKY SKIN WITH MARKS (no clear atopic/flexural pattern) = Drug reaction** (not Eczema).
- #lesson #drug-reaction #eczema [[differential-skin]] [[differential-rash]] [[differential-itch]]


<!-- 2026-12-16 22:28:39 [01a282b0] -->

<!-- 2026-12-16 — Case #144 -->
## Case #144 — Jaundice (classifier: Jaundice ✓)
**Symptoms:** Intense itchiness, nausea, exhaustion, high fever, weight loss, yellow skin (jaundice), yellow urine, stomach pain.
**Correct diagnosis:** Jaundice

### Pattern / Distinguishing clues
- **Yellow skin + yellow urine** = hallmark bilirubin accumulation → **Jaundice** (not a standalone disease but a syndrome; here used as the diagnosis label).
- Supporting features: **intense itching** (from bile salts deposited in skin), **nausea, fatigue, fever, weight loss, abdominal pain** — consistent with hepatic/biliary pathology causing jaundice.
- vs **Hepatitis:** Overlapping (fever, nausea, jaundice, fatigue) — Hepatitis is a cause of jaundice; if the label is "Jaundice," the yellow skin/urine combo is the decisive feature.
- vs **Malaria:** Fever + weight loss + fatigue overlap, but Malaria rarely causes yellow skin/urine prominently; rigors/chills more typical.
- vs **Typhoid:** Fever + abdominal pain + fatigue, but NO yellow skin/urine.
- Rule: **YELLOW SKIN + YELLOW URINE + ITCHING + NAUSEA + FEVER + FATIGUE = Jaundice.**
- #jaundice #classifier-correct [[differential-GI]] [[differential-liver]] [[differential-skin]]


<!-- 2026-12-16 22:31:24 [01a282b2] -->

<!-- 2026-12-16 — Case #145 -->
## Case #145 — Fungal Infection (classifier: Fungal Infection ✓)
**Symptoms:** Intense itching all over body, redness, skin bumps, discolored patches (different color than surrounding skin), nodules.
**Correct diagnosis:** Fungal infection

### Pattern / Distinguishing clues
- **Discolored skin patches** (hypo/hyperpigmented areas distinct from surrounding skin) = key fungal infection marker (e.g., tinea versicolor).
- **Nodules + generalized bumps + redness + widespread itching** support fungal etiology.
- vs **Drug Reaction:** Truncal rash + flaky/peeling skin with marks, acute post-drug onset; NO discolored patches.
- vs **Eczema:** Flexural, localized, chronic/atopic; NO discolored patches or nodules.
- vs **Chicken Pox:** Vesicle → crust + fever; NO discolored patches.
- vs **Scabies:** Burrows in finger webs/wrists, nocturnal itch; NO discolored patches.
- vs **Psoriasis:** Silvery plaques, chronic; patches are erythematous/scaly, not simply discolored.
- Rule: **GENERALIZED ITCH + REDNESS + BUMPS/NODULES + DISCOLORED SKIN PATCHES = Fungal infection.**
- #fungal-infection [[differential-skin]] [[differential-rash]] [[differential-itch]]


<!-- 2026-12-16 22:34:23 [01a282b5] -->

<!-- 2026-12-16 — Case #146 -->
## Case #146 — GERD (classifier: GERD — marked wrong, possible label mismatch)
**Symptoms:** Nausea after eating, vomiting entire meals, severe acid reflux pain, stomach discomfort.
**Correct diagnosis:** Gastroesophageal reflux disease (GERD)
**Classifier answer:** GERD ✗ (marked wrong — likely a label string mismatch: "GERD" vs "Gastroesophageal Reflux Disease")

### Pattern / Distinguishing clues
- **Acid reflux pain + nausea/vomiting after meals + stomach discomfort** = classic GERD presentation.
- **Vomiting entire meals** (regurgitation/emesis) distinguishes from PUD, which more typically causes epigastric pressure/fullness without full meal vomiting.
- vs **Peptic Ulcer Disease:** Epigastric pressure/fullness; sour taste + belching; less likely to vomit entire meals.
- vs **Gastroenteritis:** Acute onset, fever, diarrhea; not chronic reflux pattern.
- Rule: **ACID REFLUX PAIN + NAUSEA/VOMITING AFTER MEALS + STOMACH DISCOMFORT (chronic) = GERD.**
- Note: Classifier output "GERD" matches diagnosis "Gastroesophageal Reflux Disease" — likely a label normalization issue causing false negative.
- #GERD #classifier-label-mismatch [[differential-GI]]


<!-- 2026-12-16 22:37:00 [01a282b7] -->

<!-- 2026-12-16 — Case #147 -->
## Case #147 — Drug Reaction (classifier: Dengue ✗)
**Symptoms:** Nausea/dizziness with fever, brain fog/cloudy thinking, racing heart (palpitations), difficulty thinking, general fuzziness.
**Correct diagnosis:** Drug reaction
**Classifier error:** Predicted Dengue

### Pattern / Distinguishing clues
- **Brain fog + cloudy thinking + difficulty concentrating** = hallmark CNS/neurological side-effect of drug reaction.
- **Racing heart (palpitations)** = autonomic/cardiovascular drug side-effect; NOT typical of Dengue.
- **Nausea + dizziness + fever** = shared with Dengue, BUT Dengue also features **severe joint/bone pain ("breakbone fever")**, rash, and bleeding tendencies — none present here.
- Dengue: high fever + severe myalgia/arthralgia + retro-orbital pain + rash + possible bleeding; NO CNS fog or palpitations as primary features.
- Drug Reaction: CNS symptoms (fog, confusion, dizziness) + cardiovascular symptoms (palpitations) + fever + nausea = systemic drug-induced reaction.
- Rule: **FEVER + NAUSEA/DIZZINESS + BRAIN FOG + RACING HEART (no joint pain, no rash, no bleeding) = Drug Reaction over Dengue.**
- #drug-reaction #dengue #classifier-wrong [[differential-fever]] [[differential-rash]]


<!-- 2026-12-16 22:40:33 [01a282bb] -->

<!-- 2026-12-16 — Case #148 -->
## Case #148 — Urinary Tract Infection (classifier: correct ✓)
**Symptoms:** Low-grade fever, hematuria (bloody urine), severe headache, foul-smelling urine, urinary urgency/incontinence (sudden uncontrollable urge).
**Correct diagnosis:** Urinary tract infection

### Pattern / Distinguishing clues
- **Hematuria + foul-smelling urine + urinary urgency/incontinence** = definitive UTI triad (bladder mucosal irritation + bacterial metabolites).
- **Low-grade fever + headache** = systemic inflammatory response to ascending or established urinary infection.
- Urgency incontinence (can't control timing) = detrusor overactivity from bladder wall inflammation.
- vs **Kidney Stone**: hematuria + severe colicky flank/back pain; NO foul odor, NO fever, NO urgency incontinence.
- vs **Jaundice**: dark/tea-colored urine from bilirubin — NOT bloody; NO urinary urgency.
- Rule: **BLOODY URINE + FOUL-SMELLING URINE + URINARY URGENCY/INCONTINENCE + LOW FEVER = UTI.**
- #urinary-tract-infection [[differential-urinary]]


<!-- 2026-12-16 22:44:31 [01a282be] -->

<!-- 2026-12-16 — Case #150 -->
## Case #150 — Gastroesophageal Reflux Disease (classifier: correct ✓)
**Symptoms:** Post-meal nausea, vomiting entire meals, severe abdominal ache, terrible acid reflux.
**Correct diagnosis:** Gastroesophageal reflux disease

### Pattern / Distinguishing clues
- **Acid reflux + post-meal vomiting + severe abdominal ache** = GERD; vomiting full meals = severe regurgitation/emesis variant.
- vs **PUD**: epigastric pressure/fullness + belching + sour taste; full-meal vomiting is NOT typical of PUD.
- vs **Gastroenteritis**: acute/infectious, often includes diarrhea; lacks chronic acid reflux pattern.
- Rule: **ACID REFLUX + POST-MEAL NAUSEA/VOMITING (full meals) + ABDOMINAL PAIN = GERD.**
- #GERD [[differential-GI]]


<!-- 2026-12-16 22:47:04 [01a282c0] -->

<!-- 2026-12-16 — Case #151 -->
## Case #151 — Chicken Pox vs Dengue Fever (classifier: wrong ✗)
**Symptoms:** High fever, mild headache, fatigue, loss of appetite.
**Correct diagnosis:** Chicken pox
**Classifier error:** Predicted Dengue fever

### Pattern / Distinguishing clues
- **High fever + fatigue + loss of appetite** are SHARED by both Chicken Pox and Dengue — these alone are insufficient to distinguish them.
- **Chicken Pox key differentiator:** characteristic **vesicular rash** (itchy fluid-filled blisters spreading from trunk outward) — but even without rash mentioned, the absence of Dengue-specific features tips away from Dengue.
- **Dengue-specific features (absent here):** severe retro-orbital pain, severe myalgia/bone pain ("breakbone fever"), bleeding/petechiae, thrombocytopenia signs, rash that is petechial/maculopapular (not vesicular).
- Chicken Pox prodrome (before rash appears): high fever + fatigue + anorexia — this early-stage presentation can mimic Dengue.
- **Key rule:** High fever + fatigue + appetite loss WITHOUT bone/joint pain, retro-orbital pain, or bleeding = lean toward **Chicken Pox** over Dengue, especially in absence of Dengue hallmarks.
- vs **Dengue**: requires retro-orbital pain OR severe myalgia OR bleeding/petechiae to confidently diagnose.
- #chicken-pox #dengue #classifier-wrong [[differential-fever]] [[differential-rash]]


<!-- 2026-12-16 22:49:49 [01a282c3] -->

<!-- 2026-12-16 — Case #152 -->
## Case #152 — Jaundice (classifier: correct ✓)
**Symptoms:** Intense itching, vomiting, fatigue, weight loss, high fever, yellow skin, dark urine, abdominal pain.
**Correct diagnosis:** Jaundice

### Pattern / Distinguishing clues
- **Yellow skin + dark urine + intense pruritus (itching)** = hallmark triad of Jaundice (bilirubinemia).
- Pruritus = bile salt accumulation in skin from biliary obstruction or liver dysfunction.
- Weight loss + high fever + vomiting + abdominal pain = systemic component (infection, obstruction, or malignancy-related jaundice).
- vs **UTI**: dark urine + fever present but NO yellow skin, NO itching; UTI urine is foul-smelling/bloody, not bilirubin-based.
- vs **Hepatitis**: very similar picture; Jaundice label applies when yellowing + itching + dark urine are the dominant features.
- vs **Malaria**: fever + fatigue shared, but Malaria lacks yellow skin + pruritus as primary findings (unless severe).
- Rule: **YELLOW SKIN + DARK URINE + INTENSE ITCHING = Jaundice (not UTI, not Malaria).**
- #jaundice [[differential-liver]] [[differential-urinary]]


<!-- 2026-12-16 22:52:33 [01a282c5] -->

<!-- 2026-12-16 — Case #153 -->
## Case #153 — Malaria (classifier: correct ✓)
**Symptoms:** Chills, fever, profuse sweating, headache, nausea, vomiting, muscle soreness, itching.
**Correct diagnosis:** Malaria

### Pattern / Distinguishing clues
- **Chills + fever + sweating** = the classic Malaria triad (cyclic: rigor/cold → fever spike → drenching sweat).
- Myalgia (muscle soreness) + headache + nausea/vomiting = systemic accompaniments of Malaria.
- Itching may occur due to immune activation or fever.
- vs **Dengue**: fever + headache + myalgia shared; Dengue requires retro-orbital pain, severe bone/joint pain, petechiae/bleeding — all absent here.
- vs **Chicken Pox** (prodrome): fever + chills + nausea shared; Malaria is distinguished by chills-sweat cycle + significant myalgia, no vesicular rash expected.
- vs **Typhoid**: fever + nausea/vomiting shared; Typhoid lacks chills-sweat cycle; has stepwise fever, rose spots, relative bradycardia.
- Rule: **CHILLS + FEVER + PROFUSE SWEATING + MUSCLE SORENESS + HEADACHE + NAUSEA/VOMITING = Malaria.**
- #malaria [[differential-fever]]


<!-- 2026-12-16 22:55:19 [01a282c8] -->

<!-- 2026-12-16 — Case #154 -->
## Case #154 — Diabetes (classifier: Depression ✗)
**Symptoms:** Mood changes, difficulty concentrating, mental haziness/brain fog, difficulty with regular chores.
**Correct diagnosis:** Diabetes

### Pattern / Distinguishing clues
- Chronic hyperglycemia impairs brain function → **brain fog, poor concentration, mood changes** can be primary Diabetes symptoms even without classic polyuria/polydipsia/polyphagia.
- vs **Depression**: both share mood changes + poor concentration; Depression requires **core depressive affect** — persistent sadness, anhedonia, hopelessness, worthlessness — ABSENT here.
- **"Foggy/hazy mind" as a physical cognitive symptom** (not emotional/affective) is the tip toward Diabetes.
- Depression does NOT typically present as brain fog framed as a metabolic/physical impairment without emotional low-mood features.
- Rule: **BRAIN FOG + DIFFICULTY CONCENTRATING + MOOD CHANGES, NO core depressive affect (no sadness/anhedonia/hopelessness) = Diabetes, NOT Depression.**
- #diabetes #depression [[differential-metabolic]] [[differential-neuropsychiatric]]


<!-- 2026-12-16 22:57:56 [01a282ca] -->

<!-- 2026-12-16 — Case #155 -->
## Case #155 — Chicken Pox (classifier: Chicken Pox ✓)
**Symptoms:** Fatigue (no energy), loss of appetite, high fever, severe headache.
**Correct diagnosis:** Chicken Pox

### Pattern / Distinguishing clues
- These are **prodromal Chicken Pox** symptoms — systemic illness precedes the hallmark vesicular rash by 1–2 days.
- Fatigue + appetite loss + high fever + severe headache = canonical early Chicken Pox presentation even without rash.
- vs **Malaria**: fever + headache + fatigue shared; Malaria requires chills-sweat cycle + muscle soreness — absent here.
- vs **Typhoid**: fever + headache + appetite loss shared; Typhoid = stepwise fever, rose spots, bradycardia — absent here.
- vs **Dengue**: fever + headache + fatigue shared; Dengue = retro-orbital pain, bone pain, bleeding signs — absent here.
- Rule: **FATIGUE + APPETITE LOSS + HIGH FEVER + SEVERE HEADACHE (no rash described, no chills-sweat cycle, no bone pain) = Chicken Pox prodrome.**
- #chickenpox [[differential-fever]]


<!-- 2026-12-16 23:01:03 [01a282cd] -->

<!-- 2026-12-16 — Case #156 -->
## Case #156 — Fungal Infection (classifier: Fungal Infection ✓)
**Symptoms:** Widespread rash, intense itching/discomfort, dyschromic (discolored) spots, small lumps appearing all over skin.
**Correct diagnosis:** Fungal Infection

### Pattern / Distinguishing clues
- **Dyschromic spots** (skin discoloration) + **small lumps/papules** + **widespread rash** + **intense itching** = classic Fungal Infection presentation.
- Dyschromia (hypo- or hyperpigmented patches) is a hallmark of superficial fungal infections (e.g., tinea versicolor causes color-changing spots).
- vs **Chicken Pox**: itching + skin lesions shared; Chicken Pox = vesicular rash (fluid-filled blisters), fever, headache — no dyschromic spots.
- vs **Allergy**: itching + rash shared; Allergy = urticaria (hives), often triggered by exposure, no dyschromic discoloration or persistent lumps spreading over skin.
- Rule: **WIDESPREAD RASH + INTENSE ITCHING + DYSCHROMIC SPOTS + SMALL LUMPS (no fever, no vesicles) = Fungal Infection.**
- #fungal-infection #classifier-correct [[differential-skin]]


<!-- 2026-12-16 23:04:26 [01a282d0] -->

<!-- 2026-12-16 — Case #157 -->
## Case #157 — Varicose Veins (classifier: Varicose Veins ✗)
**Symptoms:** Calf cramping on prolonged walking/standing, bruise-like marks on calves, early fatigue.
**Correct diagnosis:** Varicose Veins

### Pattern / Distinguishing clues
- **Calf cramping (positional — worsened by standing/walking) + bruise-like discoloration on calves + limb fatigue** = hallmark Varicose Veins.
- Mechanism: venous insufficiency → blood pools in lower limbs → cramping, visible venous discoloration (hemosiderin staining/bruising appearance), heaviness/fatigue.
- vs **DVT**: calf pain + bruising shared; DVT = acute onset, unilateral swelling, warmth, redness, known risk factors — absent here.
- vs **PAD/claudication**: leg cramping on walking shared; PAD = pale/cool extremities, absent pulses, NO bruise-like discoloration.
- vs **Anemia**: fatigue shared; Anemia = pallor, dyspnea, palpitations — no limb-specific symptoms.
- Rule: **CALF CRAMPING (positional, prolonged standing) + BRUISE-LIKE CALF MARKS + EASY FATIGUE = Varicose Veins.**
- #varicose-veins [[differential-vascular]]


<!-- 2026-12-16 23:07:06 [01a282d3] -->

<!-- 2026-12-16 — Case #158 -->
## Case #158 — Allergy (classifier: Allergy ✓)
**Symptoms:** Frequent/uncontrollable sneezing, sore throat, perioral/periorbital swelling (angioedema).
**Correct diagnosis:** Allergy

### Pattern / Distinguishing clues
- **Paroxysmal uncontrollable sneezing + sore throat + lip/periorbital swelling (angioedema)** = classic Allergy presentation.
- Angioedema (swelling of lips, skin around eyes) is a hallmark allergic reaction feature — IgE-mediated mast cell degranulation.
- vs **Common Cold/Flu**: sneezing + sore throat shared; Cold/Flu = gradual onset, runny nose, fever, body aches — no angioedema.
- vs **Fungal Infection**: skin involvement shared; Fungal = dyschromic spots, small lumps, no angioedema, no sneezing.
- Key differentiator: **swelling of lips and periorbital skin (angioedema)** — this is pathognomonic of allergy, not infection.
- Rule: **PAROXYSMAL SNEEZING + SORE THROAT + ANGIOEDEMA (lip/periorbital swelling) = Allergy.**
- #allergy #classifier-correct [[differential-allergy]]


<!-- 2026-12-16 23:10:18 [01a282d6] -->

<!-- 2026-12-16 — Case #159 -->
## Case #159 — Common Cold (classifier: Common Cold ✗ — marked wrong despite matching)
**Symptoms:** Nasal congestion/stuffiness, red itchy eyes, malaise/fatigue, productive cough (hacking up mucus/gunk), scratchy/irritated throat, enlarged cervical lymph nodes (neck bumps).
**Correct diagnosis:** Common Cold

### Pattern / Distinguishing clues
- **Nasal congestion + red itchy eyes + scratchy throat + productive cough + malaise + enlarged cervical lymph nodes** = classic Common Cold.
- **Enlarged cervical lymph nodes** (reactive lymphadenopathy) is a normal immune response to upper respiratory viral infection — a key supporting feature of Common Cold.
- **Red itchy eyes** in Common Cold = viral conjunctivitis; vs Allergy = red itchy eyes + paroxysmal sneezing + angioedema (swelling), no productive cough.
- vs **Allergy**: both share congestion, red itchy eyes, scratchy throat; Allergy = angioedema, paroxysmal uncontrollable sneezing, NO lymph node enlargement, NO productive cough/gunk.
- vs **Flu/Influenza**: overlapping symptoms; Flu = sudden high fever, severe body aches, prominent fatigue — higher severity overall.
- vs **Tonsillitis**: sore throat + lymphadenopathy shared; Tonsillitis = severe sore throat, tonsillar exudate/swelling, high fever — nasal congestion/red eyes less prominent.
- Key: **CONGESTION + RED ITCHY EYES + PRODUCTIVE COUGH + ENLARGED CERVICAL NODES + SCRATCHY THROAT (no angioedema, no high fever) = Common Cold.**
- #common-cold [[differential-allergy]] [[differential-URT]]


<!-- 2026-12-16 23:13:23 [01a282d9] -->

<!-- 2026-12-16 — Case #160 -->
## Case #160 — Dimorphic Hemorrhoids (classifier: correct ✓)
**Symptoms:** Constipation, pain during bowel movements, anal soreness, rectal bleeding.
**Correct diagnosis:** Dimorphic Hemorrhoids

### Pattern / Distinguishing clues
- **Rectal bleeding + anal soreness + painful defecation + constipation** = core Dimorphic Hemorrhoids presentation.
- Dimorphic = both internal AND external hemorrhoids coexisting.
- vs **Anal Fissure**: very similar; Fissure = sharp/tearing pain, visible linear tear, blood on paper — hemorrhoids lean toward diffuse anal soreness/swelling rather than a focal tear.
- vs **Rectal Prolapse**: bleeding/discomfort shared; Prolapse = visible tissue protrusion, mucus.
- vs **Colorectal Cancer**: bleeding shared; Cancer = systemic signs (weight loss, anemia), no acute anal pain pattern.
- Rule: **CONSTIPATION + PAINFUL DEFECATION + ANAL SORENESS + RECTAL BLEEDING = Dimorphic Hemorrhoids.**
- #dimorphic-hemorrhoids [[differential-anorectal]]


<!-- 2026-12-16 23:16:13 [01a282db] -->

<!-- 2026-12-16 — Case #161 -->
## Case #161 — Urinary Tract Infection (classifier: correct ✓)
**Symptoms:** Mild fever, hematuria, persistent headache, severe involuntary urinary urgency, lower back ache.
**Correct diagnosis:** Urinary Tract Infection

### Pattern / Distinguishing clues
- **Hematuria + severe/involuntary urinary urgency + mild fever + lower back ache** = core UTI presentation.
- Lower back ache = possible upper urinary tract (kidney) involvement.
- vs **Kidney Stones**: hematuria + flank/back pain shared; stones = severe colicky pain, no fever, no urinary urgency.
- vs **STD**: urinary symptoms shared; STD = discharge, pelvic pain, no hematuria typically.
- Rule: **HEMATURIA + SEVERE URINARY URGENCY + MILD FEVER + LOWER BACK ACHE = Urinary Tract Infection.**
- #urinary-tract-infection [[differential-urinary]]


<!-- 2026-12-16 23:19:08 [01a282de] -->

<!-- 2026-12-16 — Case #162 -->
## Case #162 — Cervical Spondylosis (classifier: correct ✓)
**Symptoms:** Back pain, lingering cough, muscle weakness, dizziness, loss of equilibrium, neck pain.
**Correct diagnosis:** Cervical Spondylosis

### Pattern / Distinguishing clues
- **Neck pain + dizziness + loss of equilibrium + muscle weakness** = core Cervical Spondylosis triad (see also Case #2).
- Muscle weakness = myelopathy from spinal cord/nerve root compression.
- Lingering cough is a minor associated symptom (not diagnostic).
- vs **Rheumatoid Arthritis**: limb stiffness/weakness shared; RA = symmetric joint swelling, small joints, no dizziness/balance issues.
- vs **Multiple Sclerosis**: muscle weakness + balance issues shared; MS = relapsing-remitting neuro deficits, vision changes, fatigue — no prominent neck pain.
- Rule: **NECK PAIN + DIZZINESS + LOSS OF EQUILIBRIUM + MUSCLE WEAKNESS + BACK PAIN = Cervical Spondylosis.**
- #cervical-spondylosis [[differential-spine]] [[differential-neuro]]


<!-- 2026-12-16 23:21:50 [01a282e0] -->

<!-- 2026-12-16 — Case #163 -->
## Case #163 — Cervical Spondylosis (classifier: correct ✓)
**Symptoms:** Backache, difficulty breathing, limb weakness, balance problems, dizziness, neck pain.
**Correct diagnosis:** Cervical Spondylosis

### Pattern / Distinguishing clues
- Reinforces Cases #2, #162 pattern: **NECK PAIN + DIZZINESS + BALANCE PROBLEMS + LIMB WEAKNESS + BACKACHE = Cervical Spondylosis.**
- Difficulty breathing here = possible high cervical myelopathy affecting respiratory muscles (C3–C5 phrenic nerve).
- Limb weakness = myelopathy from spinal cord/nerve root compression.
- vs **Multiple Sclerosis**: limb weakness + balance + breathing issues shared; MS = relapsing-remitting, vision changes, no prominent neck pain.
- vs **ALS/Motor Neuron Disease**: limb weakness + breathing difficulty shared; ALS = progressive, no neck pain, no dizziness/balance.
- Rule: **NECK PAIN + DIZZINESS + BALANCE PROBLEMS + LIMB WEAKNESS + BACKACHE (+/- BREATHING DIFFICULTY) = Cervical Spondylosis.**
- #cervical-spondylosis [[differential-spine]] [[differential-neuro]]


<!-- 2026-12-16 23:26:39 [01a282e5] -->

<!-- 2026-12-16 — Case #165 -->
## Case #165 — Impetigo (classifier: correct ✓)
**Symptoms:** Extreme fever, weakness, sores on face (itchy/uncomfortable), yellow ooze from sores.
**Correct diagnosis:** Impetigo

### Pattern / Distinguishing clues
- **ITCHY FACIAL SORES + YELLOW/HONEY-COLORED OOZE + FEVER + WEAKNESS = Impetigo.**
- Yellow ooze/crusting = pathognomonic of Impetigo (bacterial skin infection — Staph aureus / Strep pyogenes).
- Sores are superficial, primarily on face (around nose/mouth), highly contagious.
- vs **Chickenpox**: itchy sores + fever shared; Chickenpox = fluid-filled vesicles, widespread distribution, no yellow pus.
- vs **Herpes Simplex (Cold Sores)**: facial sores shared; HSV = clustered vesicles perioral, burning prodrome, clear fluid — not yellow purulent discharge.
- vs **Cellulitis**: fever + skin infection shared; Cellulitis = diffuse erythema/swelling, no discrete sores or honey crusts.
- Rule: **ITCHY FACIAL SORES + YELLOW/HONEY OOZE (CRUSTING) + FEVER = Impetigo.**
- #impetigo [[differential-skin]]


<!-- 2026-12-16 23:30:17 [01a282e8] -->

<!-- 2026-12-16 — Case #166 -->
## Case #166 — Hypertension (classifier: correct ✓)
**Symptoms:** Chest pain, dizziness, pressure headache (frontal/forehead).
**Correct diagnosis:** Hypertension

### Pattern / Distinguishing clues
- **CHEST PAIN + DIZZINESS + FRONTAL PRESSURE HEADACHE = Hypertension.**
- Frontal pressure headache = hallmark hypertensive symptom (elevated BP → increased cerebral pressure sensation).
- vs **Migraine**: headache + dizziness shared; Migraine = throbbing, unilateral, photophobia/phonophobia, nausea — no chest pain.
- vs **Angina/ACS**: chest pain + dizziness shared; Angina = exertional, no prominent pressure headache.
- vs **Anxiety/Panic Attack**: all three symptoms shared; Panic = acute situational onset, hyperventilation, palpitations.
- Rule: **CHEST PAIN + DIZZINESS + CONTINUOUS FRONTAL PRESSURE HEADACHE = Hypertension.**
- #hypertension [[differential-cardiovascular]]


<!-- 2026-12-16 23:33:06 [01a282eb] -->

<!-- 2026-12-16 — Case #167 -->
## Case #167 — Psoriasis (classifier: correct ✓)
**Symptoms:** Silver-like dusting on skin (lower back and scalp), small scales that flake off easily when scratched.
**Correct diagnosis:** Psoriasis

### Pattern / Distinguishing clues
- **SILVERY/WHITE SCALES + LOWER BACK + SCALP + EASY FLAKING = Psoriasis.**
- Silvery scaling = hallmark of Psoriasis (rapid keratinocyte turnover → thick scaly plaques).
- Classic sites: scalp, lower back/sacrum, elbows, knees.
- vs **Seborrheic Dermatitis (Dandruff)**: scalp flaking shared; Dandruff = greasy yellowish flakes, no thick silvery body plaques.
- vs **Eczema**: skin scaling shared; Eczema = weeping/crusting, flexural distribution, no silvery scales.
- vs **Tinea Corporis**: scaling shared; Tinea = annular ring-shaped lesion, clear center, fungal — not diffuse silver dusting.
- Rule: **SILVER-WHITE DRY FLAKING SCALES ON LOWER BACK AND/OR SCALP = Psoriasis.**
- #psoriasis [[differential-skin]]


<!-- 2026-12-16 23:36:21 [01a282ee] -->

<!-- 2026-12-16 — Case #168 -->
## Case #168 — Cervical Spondylosis (classifier: correct ✓)
**Symptoms:** Back pain, persistent cough, arm and leg weakness, neck pain, balance issues, dizziness.
**Correct diagnosis:** Cervical Spondylosis

### Pattern / Distinguishing clues
- **NECK PAIN + BALANCE ISSUES + DIZZINESS + ARM & LEG WEAKNESS = Cervical Spondylosis.**
- Arm/leg weakness = myelopathy from cervical cord compression — key differentiator.
- Balance issues + dizziness = vertebral artery or cord involvement at cervical level.
- Persistent cough can be an incidental/associated finding.
- vs **Rheumatoid Arthritis**: limb stiffness shared; RA = symmetric small joint swelling/tenderness (hands, wrists), morning stiffness, no neurological deficits.
- vs **Multiple Sclerosis**: limb weakness + balance shared; MS = relapsing-remitting episodes, visual disturbances, bladder issues, MRI white matter lesions — no neck pain as primary driver.
- vs **Cervical Disc Herniation**: very similar; disc herniation = acute onset, radicular pain shooting to arm, dermatome pattern — spondylosis = chronic/degenerative, broader myelopathy.
- Rule: **CHRONIC NECK PAIN + DIZZINESS + BALANCE PROBLEMS + BILATERAL LIMB WEAKNESS = Cervical Spondylosis.**
- #cervical-spondylosis [[differential-neurological]] [[differential-musculoskeletal]]


<!-- 2026-12-16 23:39:06 [01a282f0] -->

<!-- 2026-12-16 — Case #169 -->
## Case #169 — Typhoid (classifier: label mismatch ✗)
**Symptoms:** Severe stomach discomfort, diarrhoea, high fever, headache, prolonged course (several days).
**Correct diagnosis:** Typhoid

### Pattern / Distinguishing clues
- **HIGH SUSTAINED FEVER + DIARRHOEA + STOMACH DISCOMFORT + HEADACHE + DAYS-LONG COURSE = Typhoid.**
- ⚠️ **Label rule:** Correct label is **"Typhoid"** — NOT "Typhoid fever" (classifier failed on label string mismatch).
- Prolonged multi-day illness = systemic Salmonella typhi infection hallmark.
- vs **Gastroenteritis**: diarrhoea + stomach pain shared; Gastroenteritis = short self-limiting course, mild/no fever, no sustained headache.
- vs **Malaria**: high fever + headache shared; Malaria = cyclical spiking fever with chills/rigors, no prominent diarrhoea.
- vs **Dengue**: high fever + headache shared; Dengue = severe myalgia, rash, retro-orbital pain, no diarrhoea.
- #typhoid #label-mismatch [[differential-infectious]]


<!-- 2026-12-16 23:41:51 [01a282f3] -->

<!-- 2026-12-16 — Case #170 -->
## Case #170 — Migraine (classifier: Diabetes mellitus ✗)
**Symptoms:** Stiff neck, eye issues, always hungry.
**Correct diagnosis:** Migraine

### Pattern / Distinguishing clues
- **STIFF NECK + EYE ISSUES (visual aura) = Migraine** — hunger alone must not override the neurological symptoms.
- Stiff neck in migraine = nuchal muscle tension during attack; eye issues = visual aura (scotoma, flickering, blurred vision).
- Hunger in migraine = premonitory/prodromal phase food craving — not the pathognomonic polyphagia of Diabetes.
- vs **Diabetes mellitus**: polyphagia shared; Diabetes = **polyuria + polydipsia + weight loss** — NO stiff neck, NO visual aura.
- Rule: **STIFF NECK + VISUAL DISTURBANCES + HUNGER (no polyuria/polydipsia) = Migraine, NOT Diabetes.**
- ⚠️ Classifier pitfall: isolated "always hungry" pulled toward Diabetes — anchor on neurological signs first.
- #migraine #diabetes-FP [[differential-neurological]]


<!-- 2026-12-16 23:44:38 [01a282f5] -->

<!-- 2026-12-16 — Case #171 -->
## Case #171 — Common Cold (classifier: correct ✓)
**Symptoms:** Cough, chills, blocked sinuses, excess mucus, chest pain, loss of smell, muscle soreness.
**Correct diagnosis:** Common Cold

### Pattern / Distinguishing clues
- **NASAL CONGESTION + EXCESS MUCUS + COUGH + LOSS OF SMELL + CHILLS + MILD MUSCLE ACHES = Common Cold.**
- Loss of smell = olfactory pathway blocked by nasal mucosal inflammation — classic Common Cold feature.
- Chest discomfort = cough-related, not lower respiratory consolidation.
- vs **Influenza**: myalgia + chills shared; Influenza = **abrupt high fever**, severe debilitating muscle aches, rapid onset — Common Cold is milder, gradual, nasal-dominant.
- vs **Sinusitis**: congestion + mucus shared; Sinusitis = localized facial pain/pressure, prolonged/bacterial course — Common Cold = short, self-limiting.
- vs **Pneumonia**: cough + chest pain shared; Pneumonia = high fever, purulent sputum, dyspnea — Common Cold = no high fever, no breathlessness.
- Rule: **NASAL CONGESTION + MUCUS + LOSS OF SMELL + COUGH + MILD SYSTEMIC SYMPTOMS (no high fever) = Common Cold.**
- #common-cold [[differential-respiratory]]


<!-- 2026-12-16 23:47:56 [01a282f8] -->

<!-- 2026-12-16 — Case #172 -->
## Case #172 — Varicose Veins (classifier: correct ✓)
**Symptoms:** Visibly prominent leg veins, discomfort, bruise-like appearance, cramps when running.
**Correct diagnosis:** Varicose Veins

### Pattern / Distinguishing clues
- **PROMINENT LEG VEINS + BRUISE-LIKE DISCOLORATION + EXERTIONAL CRAMPS = Varicose Veins.**
- Prominent veins = dilated, tortuous superficial veins from valve incompetence causing blood pooling.
- Bruise-like appearance = venous stasis discoloration (not trauma bruise).
- Cramps on running = exertion raises venous pressure in incompetent vessels → muscle cramping.
- vs **DVT**: leg pain shared; DVT = sudden onset, unilateral swelling/warmth/redness, no visible dilated surface veins.
- vs **PAD**: exertional cramps shared; PAD = claudication, cool/pale skin, diminished pulses, NO visible tortuous veins.
- vs **Cellulitis**: discoloration shared; Cellulitis = spreading erythema, warmth, fever — no dilated veins.
- Rule: **VISIBLE TORTUOUS SURFACE VEINS + HEAVINESS + EXERTIONAL CRAMPS (no acute swelling/fever/pallor) = Varicose Veins.**
- #varicose-veins [[differential-vascular]]


<!-- 2026-12-16 23:50:49 [01a282fb] -->

<!-- 2026-12-16 — Case #173 -->
## Case #173 — Diabetes (classifier: Eczema ✗)
**Symptoms:** Skin irritations/rashes in skin crevices, slow-healing cuts and bruises.
**Correct diagnosis:** Diabetes
**Classifier error:** Predicted Eczema

### Pattern / Distinguishing clues
- **RASHES IN SKIN CREVICES + SLOW WOUND HEALING = Diabetes**, not Eczema.
- Rashes in crevices (intertriginous areas) = classic diabetic skin manifestation; high glucose fosters fungal/bacterial growth in warm, moist skin folds → intertrigo-like rashes.
- **Slow healing of cuts and bruises** = hallmark of Diabetes — hyperglycemia impairs circulation, immune response, and collagen synthesis → delayed wound repair.
- vs **Eczema**: skin rashes shared; Eczema = chronic inflammatory skin condition, itchy/dry/scaly patches, often atopic (linked to asthma/allergies), **does NOT cause slow wound healing** — that's a metabolic/vascular clue pointing firmly to Diabetes.
- Rule: **SKIN RASHES (especially in folds/crevices) + POOR/SLOW WOUND HEALING = Diabetes** (not a primary skin condition like Eczema).
- #diabetes #classifier-wrong #eczema-FP [[differential-metabolic]] [[differential-dermatology]]


<!-- 2026-12-16 23:53:42 [01a282fd] -->

<!-- 2026-12-16 — Case #174 -->
## Case #174 — Acne (classifier: Acne ✓)
**Symptoms:** Large rash on skin, face covered in blackheads and pus-filled pimples, skin crawling sensation.
**Correct diagnosis:** Acne
**Classifier answer:** Acne ✓

### Pattern / Distinguishing clues
- **BLACKHEADS + PUS-FILLED PIMPLES ON FACE = Acne** — comedones (blackheads/whiteheads) and pustules are pathognomonic of acne vulgaris.
- "Skin crawling" = itching/irritation sensation from inflamed follicles.
- Sudden onset ("discovered yesterday") is consistent with an acne flare.
- vs **Rosacea**: facial redness/pimples shared; Rosacea = persistent redness, flushing, telangiectasia, NO blackheads/comedones — comedones are specific to Acne.
- vs **Folliculitis**: pus-filled bumps shared; Folliculitis = hair follicle infection, often on body/scalp, not centered on face with blackheads.
- vs **Eczema**: rash + skin irritation shared; Eczema = dry, scaly, itchy patches — NO blackheads or pustules.
- Rule: **FACIAL BLACKHEADS + PUSTULES (pus-filled pimples) = Acne** (comedones are the key differentiator).
- #acne #classifier-correct [[differential-dermatology]]


<!-- 2026-12-16 23:56:53 [01a28300] -->

<!-- 2026-12-16 — Case #175 -->
## Case #175 — GERD (classifier: undefined ✗)
**Symptoms:** Chronic bad breath, sour taste in mouth, difficulty swallowing, tingling sensation in throat.
**Correct diagnosis:** Gastroesophageal Reflux Disease (GERD)
**Classifier answer:** undefined ✗

### Pattern / Distinguishing clues
- **SOUR TASTE + CHRONIC BAD BREATH + THROAT TINGLING + DYSPHAGIA = GERD** — all symptoms stem from repeated acid reflux reaching the esophagus/throat.
- Bad breath (halitosis) = chronic gastric acid/content in esophagus and oral cavity.
- Throat tingling + difficulty swallowing = esophagitis from acid irritation causing mucosal inflammation.
- vs **Peptic Ulcer Disease (PUD)**: sour taste shared; PUD = **epigastric/upper abdominal pressure or pain** as the dominant symptom, NOT throat-level symptoms — throat tingling and dysphagia push toward GERD.
- vs **Pharyngitis**: throat discomfort + swallowing difficulty shared; Pharyngitis = acute onset, sore/painful throat, fever, tonsillar exudate — no sour taste, no halitosis from acid.
- vs **Esophageal Cancer**: dysphagia shared; Cancer = progressive dysphagia (solids → liquids), weight loss, older patient — no sour/acid taste pattern.
- Rule: **SOUR MOUTH TASTE + HALITOSIS + THROAT TINGLING/DYSPHAGIA (no prominent epigastric pain) = GERD.**
- #GERD #classifier-wrong [[differential-GI]]


<!-- 2026-12-17 00:00:03 [01a28303] -->

<!-- 2026-12-16 — Case #176 -->
## Case #176 — GERD (classifier: Hiatal Hernia ✗)
**Symptoms:** Constant sour taste in mouth (even without acidic food), lump in throat (globus sensation), hiccups.
**Correct diagnosis:** Gastroesophageal Reflux Disease (GERD)
**Classifier answer:** Hiatal Hernia ✗

### Pattern / Distinguishing clues
- **PERSISTENT SOUR TASTE + GLOBUS SENSATION + HICCUPS = GERD** — all are classic GERD symptoms (esophageal + extra-esophageal).
- Sour taste even without acidic food = baseline chronic acid reflux, not triggered by diet → strongly GERD.
- Globus (lump in throat) = pharyngo-esophageal irritation from acid; well-known atypical GERD symptom.
- Hiccups = diaphragmatic irritation from refluxed acid; another atypical GERD symptom.
- vs **Hiatal Hernia**: Hiatal Hernia is an *anatomical* condition (stomach through diaphragm) that predisposes to GERD; it shares reflux-like symptoms but presents more as post-meal/positional chest discomfort — **globus sensation and constant sour taste without dietary trigger point to GERD, not Hiatal Hernia**.
- Key differentiator: **Hiatal Hernia = structural/anatomical complaint**; **GERD = symptomatic acid reflux pattern** (sour taste, globus, hiccups, heartburn).
- #GERD #classifier-wrong #hiatal-hernia-FP [[differential-GI]]


<!-- 2026-12-17 00:01:56 [01a28305] -->

<!-- Case #177 — Drug Reaction (classifier: Drug Reaction ✓) -->
## Case #177 — Drug Reaction
**Symptoms:** Metallic aftertaste on tongue, change in taste and scent, occasional acute muscle and joint ache.
**Correct diagnosis:** Drug Reaction

### Pattern / Distinguishing clues
- **METALLIC TASTE + TASTE & SMELL CHANGES + ACUTE MUSCLE/JOINT ACHES = Drug Reaction.**
- Metallic taste (not sour/acid) = hallmark drug adverse effect; distinguishes from GERD (sour taste) and viral illness.
- Combined taste + smell sensory disruption = systemic drug effect on sensory pathways.
- Myalgia/arthralgia = drug-induced, occurring without fever or infection signs.
- vs **GERD**: GERD = sour/acid taste, heartburn — NOT metallic taste, smell changes, or myalgia.
- vs **Viral illness**: shares muscle aches + taste/smell loss; Viral = fever, cough, congestion — no metallic taste.
- Rule: **METALLIC AFTERTASTE + ALTERED TASTE & SMELL + MUSCLE/JOINT ACHES (no infection signs) = Drug Reaction.**
- #drug-reaction #classifier-correct [[differential-systemic]]


<!-- 2026-12-17 00:04:02 [01a28307] -->

<!-- Case #178 — Urinary Tract Infection (classifier: wrong) -->
## Case #178 — Urinary Tract Infection (UTI)
**Symptoms:** Frequent intense abrupt urge to urinate, hematuria, foul-smelling urine.
**Correct diagnosis:** Urinary Tract Infection (UTI)

### Pattern / Distinguishing clues
- **FREQUENT URGENT URINATION + HEMATURIA + FOUL-SMELLING URINE = UTI.**
- Urinary urgency = bladder/urethral mucosal irritation from bacteria.
- Hematuria = hemorrhagic cystitis; foul odor = bacterial metabolite byproducts in urine.
- vs **Kidney Stones**: hematuria + urgency shared; Kidney Stones = severe colicky flank pain radiating to groin, no foul odor.
- vs **Overactive Bladder**: urgency shared; OAB = no hematuria, no odor, no infection signs.
- vs **Bladder Cancer**: hematuria shared; Cancer = painless/chronic hematuria, no acute urgency or foul smell.
- Rule: **ACUTE URGENCY + HEMATURIA + FOUL URINE SMELL (no flank/colicky pain) = UTI.**
- #UTI #classifier-wrong [[differential-urological]]


<!-- 2026-12-17 00:06:12 [01a28309] -->

<!-- Case #179 — Jaundice (classifier: wrong) -->
## Case #179 — Jaundice
**Symptoms:** Itching, vomiting, weight loss, fatigue, yellow skin (jaundice), high fever, stomach ache, dark urine.
**Correct diagnosis:** Jaundice

### Pattern / Distinguishing clues
- **YELLOW SKIN + DARK URINE + ITCHING + FEVER + VOMITING + WEIGHT LOSS + FATIGUE = Jaundice.**
- Yellow skin (icterus) = bilirubin deposition in skin/sclera — pathognomonic for jaundice.
- Dark urine (bilirubinuria) = excess conjugated bilirubin excreted via kidneys; hallmark of jaundice.
- Pruritus (itching) = bile salt deposition in skin from cholestasis.
- Fever + stomach ache = underlying cause (hepatitis, biliary obstruction, cholangitis, hemolysis).
- Weight loss + fatigue = systemic involvement (liver dysfunction or malignancy-related).
- vs **Hepatitis**: overlapping symptoms; Hepatitis IS a cause of jaundice — but the umbrella diagnosis here is Jaundice (the presentation, not the etiology).
- vs **Urinary Tract Infection**: dark urine shared; UTI = urgency, foul smell, no yellow skin or itching.
- vs **Malaria**: fever + vomiting + fatigue shared; Malaria = chills/rigors, no yellow skin in early stages (though can cause jaundice in severe cases).
- Rule: **YELLOW SKIN + DARK URINE + PRURITUS (itching) = Jaundice — the triad is conclusive.**
- #jaundice #classifier-wrong [[differential-hepatobiliary]]


<!-- 2026-12-17 00:08:32 [01a2830b] -->

<!-- Case #180 — Drug Reaction (classifier: wrong) -->
## Case #180 — Drug Reaction (systemic, CNS involvement)
**Symptoms:** Fever, dizziness/lightheadedness, tachycardia (fast heart rate), confusion, cognitive fog.
**Correct diagnosis:** Drug Reaction

### Pattern / Distinguishing clues
- **FEVER + TACHYCARDIA + DIZZINESS + ACUTE CONFUSION/COGNITIVE FOG = Drug Reaction (systemic).**
- Multi-system involvement (cardiovascular + CNS + thermoregulatory) without focal infection source = hallmark of systemic drug reaction.
- Acute confusion/cognitive fog = CNS drug effect (encephalopathy-like); this symptom cluster distinguishes drug reaction from simple viral illness.
- Tachycardia = autonomic/cardiovascular drug effect or hypersensitivity.
- vs **Viral Infection**: fever + dizziness shared; Viral = cough, congestion, myalgia — no acute confusion.
- vs **Sepsis**: fever + tachycardia + confusion shared; Sepsis = identifiable infection source; drug reaction = drug exposure history.
- vs **Hypoglycemia**: dizziness + confusion shared; Hypoglycemia = no fever, sweating/shakiness, glucose-responsive.
- vs **Panic Attack**: tachycardia + dizziness shared; Panic = no fever, no confusion.
- Rule: **FEVER + RAPID HEART RATE + DIZZINESS + CONFUSION (multi-system, no focal infection) = Drug Reaction.**
- #drug-reaction #classifier-wrong [[differential-systemic]]


<!-- 2026-12-17 00:10:32 [01a2830d] -->

<!-- Case #181 — Allergy vs Allergic Rhinitis -->
## Case #181 — Allergy (systemic) vs Allergic Rhinitis
**Symptoms:** Sore throat, uncontrollable sneezing, periorbital swelling, lip swelling (angioedema).
**Correct diagnosis:** Allergy

### Pattern / Distinguishing clues
- **SNEEZING + ANGIOEDEMA (periorbital/lip swelling) = Allergy (systemic), NOT Allergic Rhinitis.**
- Angioedema = swelling of deeper dermis/subcutaneous tissue; classic sites: around eyes, lips — hallmark of systemic IgE-mediated allergic response.
- Allergic Rhinitis is confined to nasal mucosa: sneezing + runny nose + nasal congestion + itchy eyes — **NO angioedema**.
- Upgrade rule: **ANY angioedema present → classify as Allergy, not Allergic Rhinitis.**
- vs **Allergic Rhinitis**: sneezing shared; AR = purely nasal/ocular mucosal symptoms, no tissue swelling.
- vs **Anaphylaxis**: angioedema shared; Anaphylaxis = additionally hypotension, urticaria, bronchospasm — more severe.
- Rule: **ANGIOEDEMA (eyes or lips swelling) + SNEEZING = Allergy (systemic).**
- #allergy #allergic-rhinitis-FP [[differential-allergy-immunology]]


<!-- 2026-12-17 00:12:56 [01a2830f] -->

<!-- Case #182 — Peptic Ulcer Disease vs GERD/Gastritis -->
## Case #182 — Peptic Ulcer Disease (weight loss + antacid relief + mouth pain)
**Symptoms:** Unintentional weight loss, difficulty gaining weight, pain relieved by antacids, severe mouth pain.
**Correct diagnosis:** Peptic Ulcer Disease (PUD)

### Pattern / Distinguishing clues
- **UNINTENTIONAL WEIGHT LOSS + ANTACID-RELIEVED PAIN = PUD, not GERD.**
- Weight loss in PUD = eating triggers/worsens pain → food avoidance → nutritional deficit; difficulty gaining weight follows.
- Antacid relief = confirms acid-related pathology; differentiates from non-acid GI causes.
- Mouth pain = may reflect oral ulceration (H. pylori-associated or nutritional deficiency from PUD malnutrition) or acid regurgitation irritating oral mucosa.
- vs **GERD**: antacid relief shared; GERD = heartburn, regurgitation, throat symptoms — **no significant weight loss**.
- vs **Gastritis**: antacid relief + epigastric pain shared; Gastritis = milder, no prominent weight loss.
- Upgrade rule: **ANTACID-RELIEVED PAIN + WEIGHT LOSS → PUD over GERD.**
- #peptic-ulcer-disease #GERD-differential [[differential-GI]]


<!-- 2026-12-17 00:15:01 [01a28311] -->

<!-- Case #183 — Malaria -->
## Case #183 — Malaria (chills + fever + sweats + myalgia)
**Symptoms:** Severe itching, chills, vomiting, high fever, profuse sweating, headache, nausea, muscle pain.
**Correct diagnosis:** Malaria

### Pattern / Distinguishing clues
- **Classic triad: CHILLS → HIGH FEVER → DRENCHING SWEATS (cyclic) = Malaria.**
- Muscle pain + headache + nausea/vomiting = systemic parasitemia response.
- Severe itching = feature of Malaria (P. falciparum) or antimalarial drug effect.
- vs **Influenza**: fever + chills + myalgia + headache shared; Influenza = respiratory symptoms (cough, sore throat) — no sweat cycles, no vomiting.
- vs **Dengue**: fever + headache + myalgia shared; Dengue = severe bone/joint pain, rash — no chills-fever-sweat cycle.
- vs **Typhoid**: fever + headache + nausea shared; Typhoid = stepwise fever, rose spots — no chills-sweat cyclicity.
- Key differentiator: **cyclic chills-fever-sweat pattern** is pathognomonic for Malaria.
- #malaria [[differential-infectious]]


<!-- 2026-12-17 00:17:26 [01a28313] -->

<!-- Case #184 — Bronchial Asthma -->
## Case #184 — Bronchial Asthma (cough + labored breathing + mucus)
**Symptoms:** Nagging persistent cough, labored breathing, very high fever, weakness/fatigue, excessive mucus production.
**Correct diagnosis:** Bronchial Asthma

### Pattern / Distinguishing clues
- **NAGGING COUGH + LABORED BREATHING + EXCESSIVE MUCUS = Bronchial Asthma.**
- Labored breathing = bronchospasm/airway narrowing — key Asthma marker.
- Persistent/nagging cough = airway hyperreactivity hallmark.
- Excessive mucus = goblet cell hypersecretion in inflamed airways.
- High fever + fatigue = infection-triggered Asthma exacerbation (common trigger).
- vs **Pneumonia**: cough + fever + mucus + fatigue shared; Pneumonia = colored sputum, chest pain, consolidation — no bronchospasm/wheeze.
- vs **Bronchitis**: cough + mucus shared; Bronchitis = no episodic breathlessness/bronchospasm.
- vs **COPD**: labored breathing + cough + mucus shared; COPD = chronic smoker, progressive — no reversible episodic bronchospasm.
- Differentiator: **LABORED BREATHING (bronchospasm) + NAGGING COUGH** combination = Asthma over other respiratory dx.
- #bronchial-asthma [[differential-respiratory]]


<!-- 2026-12-17 00:19:25 [01a28315] -->

<!-- Case #185 — Diabetes (dry mouth + polyphagia + fatigue) -->
## Case #185 — Diabetes (polydipsia + polyphagia + fatigue)
**Symptoms:** Dry throat/mouth, increased hunger, exhaustion/fatigue.
**Correct diagnosis:** Diabetes

### Pattern / Distinguishing clues
- **DRY MOUTH/THROAT + INCREASED HUNGER + FATIGUE = Diabetes.**
- Dry mouth = osmotic dehydration from hyperglycemia → polydipsia presentation.
- Increased hunger (polyphagia) = glucose uptake failure → persistent cellular hunger.
- Fatigue = energy deficit despite hyperglycemia (glucose unavailable to cells).
- Classic triad: **polydipsia + polyphagia + polyuria**; any combination flags Diabetes.
- vs **Hyperthyroidism**: hunger + fatigue shared; Hyperthyroidism = weight loss, palpitations, heat intolerance — no dry mouth.
- vs **Anemia**: fatigue shared; Anemia = pallor, dizziness, dyspnea — no dry mouth or polyphagia.
- #diabetes [[differential-metabolic]]


<!-- 2026-12-17 00:21:34 [01a28317] -->

<!-- Case #186 — Drug Reaction (fever + confusion + tachycardia + dizziness) -->
## Case #186 — Drug Reaction
**Symptoms:** Lightheadedness/dizziness, fever, mental confusion/muddled thinking, racing heart (tachycardia), cognitive haziness.
**Correct diagnosis:** Drug Reaction

### Pattern / Distinguishing clues
- **FEVER + TACHYCARDIA + CONFUSION + DIZZINESS (multi-system, no localizing signs) = Drug Reaction.**
- Drug-induced fever = pharmacological/immune mechanism, not infectious.
- Tachycardia = cardiovascular drug effect (autonomic dysregulation or hypotension reflex).
- Confusion/cognitive haze = CNS drug effect or drug-induced fever affecting cognition.
- Dizziness/lightheadedness = drug-induced hypotension or vestibular effect.
- Multi-system involvement without organ-specific localizing signs (no neck stiffness, no abdominal pain, no rigors) tips toward Drug Reaction.
- vs **Malaria**: fever + confusion + dizziness shared; Malaria = cyclical chills/rigors, sweating — no tachycardia as dominant complaint.
- vs **Typhoid**: fever + confusion shared; Typhoid = stepwise fever, abdominal symptoms, relative bradycardia (NOT tachycardia).
- vs **Meningitis**: fever + confusion + dizziness shared; Meningitis = headache, neck stiffness, photophobia — no tachycardia.
- vs **Anxiety/Panic**: tachycardia + dizziness + confusion shared; Panic = NO fever.
- Rule: **When fever + tachycardia + confusion + dizziness co-occur with no organ-localizing signs → Drug Reaction.**
- #drug-reaction [[differential-pharmacological]]


<!-- 2026-12-17 00:23:43 [01a28319] -->

<!-- Case #187 — Dengue (itchy rash + anorexia + fatigue) -->
## Case #187 — Dengue
**Symptoms:** Itchy body rashes, loss of appetite, fatigue/tiredness, general malaise.
**Correct diagnosis:** Dengue

### Pattern / Distinguishing clues
- **ITCHY RASH + LOSS OF APPETITE + FATIGUE + MALAISE = Dengue** (not Chicken Pox).
- Dengue rash = maculopapular/petechial, itchy, appears on body after systemic symptoms begin.
- Systemic symptoms dominate in Dengue: fatigue, anorexia, malaise, often high fever, myalgia/bone pain ("breakbone fever").
- vs **Chicken Pox**: itchy rash shared; Chicken Pox = **vesicular blisters in successive crops** (macule→papule→vesicle→crust), mild fever — rash is THE defining feature, not systemic anorexia/fatigue.
- vs **Measles**: rash + fatigue + anorexia shared; Measles = 3 C's (cough, coryza, conjunctivitis) + Koplik spots — rash is NOT itchy.
- vs **Malaria**: fatigue + malaise shared; Malaria = cyclical fever with chills/rigors — no rash.
- Rule: **When itchy rash + prominent systemic symptoms (appetite loss, fatigue, malaise) WITHOUT vesicles/blisters → Dengue over Chicken Pox.**
- #dengue #chickenpox-FP [[differential-infectious]]


<!-- 2026-12-17 00:25:59 [01a2831b] -->

<!-- Case #188 — Varicose Veins (calf cramps + exertional fatigue + obesity) -->
## Case #188 — Varicose Veins
**Symptoms:** Calf cramps making walking difficult, exertional fatigue, obesity (patient-reported cause).
**Correct diagnosis:** Varicose Veins

### Pattern / Distinguishing clues
- **CALF CRAMPS ON WALKING + EXERTIONAL LEG FATIGUE + OBESITY = Varicose Veins.**
- Cramps = venous pooling → muscle ischemia from impaired venous return; worse with prolonged walking/standing.
- Exertional fatigue = heavy/tired legs from venous insufficiency.
- Obesity is a direct risk factor (raises lower-limb venous pressure) — patient self-attribution supports the diagnosis.
- **No visible veins needed**: symptoms can precede or exist without visibly enlarged surface veins.
- vs **PAD**: calf cramps + walking difficulty shared; PAD = ischemic claudication (pain stops with rest), absent pulses, cold extremities — no obesity link.
- vs **DVT**: calf pain shared; DVT = acute unilateral swelling, warmth, redness — not chronic/exertional.
- vs **Hypothyroidism**: fatigue + obesity shared; Hypothyroidism = cold intolerance, dry skin, constipation — no exertional calf cramps.
- Rule: **Chronic exertional calf cramps + leg fatigue + obesity (no acute/vascular emergency signs) → Varicose Veins.**
- #varicose-veins #classifier-no-answer [[differential-vascular]]


<!-- 2026-12-17 00:28:26 [01a2831d] -->

<!-- Case #189 — Allergy (throat itchiness + exhaustion + muscle burning + body cramps) -->
## Case #189 — Allergy
**Symptoms:** Exhaustion, terrible taste in mouth, throat itchiness, burning/uncomfortable muscles, body-wide cramps.
**Correct diagnosis:** Allergy

### Pattern / Distinguishing clues
- **THROAT ITCHINESS + BAD TASTE + EXHAUSTION + MUSCLE BURNING + BODY CRAMPS = Allergy.**
- Throat itchiness = histamine-mediated mucosal irritation — a hallmark allergic symptom.
- Exhaustion = systemic immune activation (histamine/cytokine release).
- Bad taste = post-nasal drip or oral mucosal irritation from allergic response.
- Muscle burning + generalized cramps = systemic inflammatory response in allergy.
- vs **GERD**: bad taste + throat irritation shared; GERD = sour/acid taste, dysphagia — no itchiness or muscle cramps.
- vs **Viral illness/Dengue**: exhaustion + muscle aches shared; those = fever, rash — no throat itchiness.
- vs **Fibromyalgia**: muscle burning + fatigue shared; Fibromyalgia = chronic widespread pain, no throat itch or bad taste.
- Rule: **THROAT ITCHINESS (key allergic hallmark) + SYSTEMIC FATIGUE + MUSCLE DISCOMFORT + BAD TASTE (no fever, no acid reflux signs) = Allergy.**
- #allergy #classifier-correct [[differential-immune]]


<!-- 2026-12-17 00:30:34 [01a2831f] -->

<!-- Case #190 — Arthritis (swollen joints + stiffness + painful walking + muscle weakness) -->
## Case #190 — Arthritis
**Symptoms:** Muscle weakness, neck stiffness, swollen joints, difficulty walking, joint stiffness, painful walking.
**Correct diagnosis:** Arthritis

### Pattern / Distinguishing clues
- **SWOLLEN JOINTS + JOINT STIFFNESS + PAINFUL WALKING + MUSCLE WEAKNESS + NECK STIFFNESS = Arthritis.**
- Swollen joints = synovial inflammation — cardinal Arthritis sign.
- Stiffness + painful walking = inflamed weight-bearing joints limiting mobility.
- Neck stiffness = cervical joint involvement (Rheumatoid or Osteoarthritis).
- Muscle weakness = secondary to joint disuse/pain inhibition.
- vs **Cervical Spondylosis**: neck stiffness + walking difficulty shared; Cervical Spondylosis = neurological signs (dizziness, balance issues, myelopathy) — NO peripheral joint swelling.
- vs **Fibromyalgia**: stiffness + weakness shared; Fibromyalgia = tender points, NO joint swelling.
- vs **Gout**: joint swelling + walking pain shared; Gout = acute episodic monoarthritis (big toe/ankle) — no neck involvement or generalized weakness.
- vs **Lupus**: joint swelling + weakness shared; Lupus = butterfly rash, systemic organ signs — not joint-dominant alone.
- Rule: **SWOLLEN JOINTS + STIFFNESS + PAINFUL WALKING + MUSCLE WEAKNESS (no neurological deficits, no rash, no acute monoarthritis) = Arthritis.**
- #arthritis #classifier-no-answer [[differential-musculoskeletal]]


<!-- 2026-12-17 00:33:54 [01a28322] -->

<!-- Case #193 — Psoriasis (nail pitting + skin hypersensitivity) -->
## Case #193 — Psoriasis
**Symptoms:** Extremely sensitive skin irritated by temperature/humidity changes, nail dents (nail pitting).
**Correct diagnosis:** Psoriasis

### Pattern / Distinguishing clues
- **NAIL PITTING (dents on nails) + SKIN HYPERSENSITIVITY TO ENVIRONMENTAL CHANGES = Psoriasis.**
- Nail pitting = small depressions in nail plate from psoriatic involvement of nail matrix — classic Psoriasis sign.
- Skin hypersensitivity to temperature/humidity = Koebner-like reactivity of psoriatic skin to external stimuli.
- Classifier trap: nail changes → "Nail Patches" label; but **pitting/dents specifically** are pathognomonic of Psoriasis, not a generic nail condition.
- vs **Eczema**: skin irritation shared; Eczema = itchy weeping/crusty patches, NO nail pitting.
- vs **Contact Dermatitis**: environmental skin irritation shared; Contact Dermatitis = localized acute reaction, no nail involvement.
- vs **Onychomycosis**: nail changes shared; Onychomycosis = thickened/discolored/crumbling nails — NOT pitting; no skin hypersensitivity.
- Rule: **NAIL PITTING + SKIN HYPERSENSITIVITY TO ENVIRONMENTAL TRIGGERS (no thick/discolored nails, no weeping rash) = Psoriasis.**
- #psoriasis #classifier-wrong [[differential-dermatology]]


<!-- 2026-12-17 01:17:28 [01a2834a] -->

<!-- Case #234 — Chicken Pox (classifier: no answer ✗) -->
## Case #234 — Chicken Pox
**Symptoms:** Red swollen spots all over body, itchy when touched, high fever, headache, exhaustion.
**Correct diagnosis:** Chicken Pox

### Pattern / Distinguishing clues
- **GENERALIZED ITCHY RED/SWOLLEN SPOTS + HIGH FEVER + HEADACHE + FATIGUE = Chicken Pox.**
- Generalized vesicular/swollen rash = Varicella zoster; spreads over entire body.
- **Itch on touch** = key — Chicken Pox vesicles are intensely pruritic; distinguishes from measles rash (non-itchy).
- Systemic fever + headache + exhaustion = viral prodrome of Varicella.
- vs **Measles**: rash + fever shared; Measles = flat maculopapular rash head-to-toe progression, Koplik spots, NOT itchy vesicles.
- vs **Urticaria/Hives**: itchy raised spots shared; Urticaria = no fever/headache, allergen-triggered, transient wheals.
- vs **Scabies**: itchy skin spots shared; Scabies = burrows, no high fever or headache.
- Rule: **ITCHY SWOLLEN SPOTS COVERING WHOLE BODY + HIGH FEVER + HEADACHE + FATIGUE = Chicken Pox.**
- #chickenpox #classifier-no-answer [[differential-infectious]]


<!-- 2026-12-17 01:20:22 [01a2834d] -->

<!-- Case #235 — Migraine (classifier: Migraine ✓) -->
## Case #235 — Migraine
**Symptoms:** Acidity, indigestion, frequent headaches, blurred/distorted vision, excessive hunger, stiff neck, depression, irritability, visual disturbance.
**Correct diagnosis:** Migraine

### Pattern / Distinguishing clues
- **EPISODIC HEADACHE + VISUAL AURA + MOOD PRODROME + GI SYMPTOMS + NECK STIFFNESS = Migraine.**
- Blurred/distorted vision = **migraine aura** — pathognomonic visual phenomenon.
- Depression + irritability = **prodromal phase** (hours before headache); helps distinguish from other headache types.
- Excessive hunger = food cravings as prodromal feature of migraine.
- Acidity + indigestion = GI accompaniments (gastric stasis during migraine attack).
- Stiff neck = tension/referred pain component in migraine; NOT meningitis if no fever or acute signs.
- vs **Meningitis**: headache + stiff neck + visual disturbance shared; Meningitis = fever, acute severe onset, Kernig/Brudzinski signs — NOT episodic with prodrome/aura.
- vs **Hypertensive Crisis**: headache + visual disturbance shared; no BP crisis features, no aura pattern.
- vs **GERD/PUD**: GI acidity shared; those diagnoses have NO headache or visual aura.
- Rule: **VISUAL AURA + MOOD/HUNGER PRODROME + HEADACHE + GI SYMPTOMS + NECK STIFFNESS (no fever, not acute/meningeal) = Migraine.**
- #migraine #classifier-correct [[differential-neurological]]


<!-- 2026-12-17 01:23:14 [01a2834f] -->

<!-- Case #236 — Jaundice (classifier: Jaundice ✓) -->
## Case #236 — Jaundice
**Symptoms:** Intense itching, vomiting, fatigue, weight loss, high fever, yellow skin (jaundice), dark urine, abdominal pain.
**Correct diagnosis:** Jaundice

### Pattern / Distinguishing clues
- **YELLOW SKIN + DARK URINE + ITCHING + ABDOMINAL PAIN + FEVER + VOMITING + FATIGUE + WEIGHT LOSS = Jaundice.**
- Yellow skin (icterus) = bilirubin deposition in skin — pathognomonic sign of Jaundice.
- Dark urine = bilirubinuria (excess bilirubin excreted in urine) — hallmark of jaundice.
- Intense itching (pruritus) = bile salt accumulation in skin from cholestasis.
- Abdominal pain = liver/biliary tract involvement (hepatitis, cholecystitis, obstruction).
- High fever = infectious/inflammatory etiology (viral hepatitis, cholangitis, leptospirosis).
- Fatigue + weight loss = systemic involvement from liver dysfunction.
- vs **Hepatitis**: overlapping; Hepatitis is a common *cause* of Jaundice — jaundice is the syndrome, hepatitis the etiology. If yellow skin + dark urine present, classify as Jaundice.
- vs **Malaria**: high fever + fatigue shared; Malaria = cyclic chills/rigors, no yellow skin or dark urine from bilirubin.
- vs **Peptic Ulcer/GERD**: vomiting + abdominal pain shared; those = no yellow skin, no dark urine.
- vs **Hypothyroidism**: fatigue + weight changes shared; Hypothyroidism = no jaundice, no dark urine, no fever.
- Rule: **YELLOW SKIN + DARK URINE + PRURITIS + ABDOMINAL PAIN ± FEVER = Jaundice.**
- #jaundice #classifier-correct [[differential-hepatic]]


<!-- 2026-12-17 01:26:00 [01a28352] -->

<!-- 2026-12-17 — Case #237 — Bronchial Asthma (classifier: no answer ✗) -->
## Case #237 — Bronchial Asthma
**Symptoms:** Breathing issues, persistent cough, exhaustion/fatigue, thick mucoid sputum, very high fever.
**Correct diagnosis:** Bronchial Asthma

### Pattern / Distinguishing clues
- **BREATHING DIFFICULTY + PERSISTENT COUGH + THICK MUCOID SPUTUM + HIGH FEVER + EXHAUSTION = Bronchial Asthma.**
- Thick **mucoid** (not purulent/yellow-green) sputum = mucus hypersecretion from airway inflammation — hallmark of Bronchial Asthma.
- Breathing difficulty = bronchospasm + airway obstruction (dyspnea, wheezing).
- High fever = common during asthma exacerbations, often infection-triggered.
- Exhaustion = increased work of breathing + systemic inflammation.
- vs **Pneumonia**: fever + cough + sputum + fatigue shared; Pneumonia = **purulent** (yellow/green) sputum, localized crackles/consolidation — sputum character differentiates.
- vs **Acute Bronchitis**: cough + sputum + fever shared; Bronchitis = milder, no prominent breathing difficulty/bronchospasm pattern.
- vs **Tuberculosis**: cough + fever + fatigue shared; TB = chronic low-grade fever, night sweats, hemoptysis, weight loss — not acute mucoid sputum with breathing crisis.
- Key rule: **THICK MUCOID SPUTUM + BREATHING DIFFICULTY (bronchospasm) + FEVER + COUGH = Bronchial Asthma** (not Pneumonia, not Bronchitis).
- #bronchial-asthma #classifier-no-answer [[differential-respiratory]]


<!-- 2026-12-17 01:28:42 [01a28354] -->

<!-- 2026-12-17 — Case #238 — Peptic Ulcer Disease (classifier: no answer ✗) -->
## Case #238 — Peptic Ulcer Disease (repeat pattern)
**Symptoms:** Sour/acidic taste in mouth, belching/burping, upper abdominal pressure or fullness (a few hours).
**Correct diagnosis:** Peptic Ulcer Disease

### Pattern / Distinguishing clues
- **SOUR TASTE + BELCHING + UPPER ABDOMINAL PRESSURE/FULLNESS = Peptic Ulcer Disease** (not GERD).
- This is the same pattern as Case #1 — a recurring classifier failure point.
- **Upper abdominal pressure/fullness** = hallmark PUD symptom (epigastric location, ulcer-driven discomfort).
- GERD shares sour taste + belching but presents with **chest/throat burning, regurgitation, dysphagia, throat tingling** — NOT epigastric pressure.
- Key differentiator: **symptom location** — abdomen (PUD) vs chest/throat (GERD).
- Rule: **SOUR TASTE + BELCHING + UPPER ABDOMINAL PRESSURE (no chest/throat burning) = Peptic Ulcer Disease.**
- #peptic-ulcer-disease #classifier-no-answer #GERD-FP [[differential-GI]]


<!-- 2026-12-17 01:31:31 [01a28357] -->

<!-- 2026-12-17 — Case #239 — Chicken Pox (classifier: no answer ✗) -->
## Case #239 — Chicken Pox
**Symptoms:** Little red spots all over body, loss of appetite, nightly exhaustion, severe headache.
**Correct diagnosis:** Chicken Pox

### Pattern / Distinguishing clues
- **GENERALIZED LITTLE RED SPOTS ALL OVER BODY + LOSS OF APPETITE + EXHAUSTION + HEADACHE = Chicken Pox.**
- Red spots widespread = varicella rash (starts as macules/papules over entire body, later vesicles → crusts).
- Systemic viral prodrome: appetite loss + exhaustion + headache = typical pre-rash/concurrent viral symptoms of varicella.
- vs **Measles**: rash + malaise shared; Measles = cephalocaudal rash spread, Koplik's spots, 3 Cs (cough, coryza, conjunctivitis).
- vs **Dengue**: headache + rash shared; Dengue = severe myalgia/arthralgia, petechiae, NOT generalized red spots all over.
- vs **Typhoid**: appetite loss + headache + fatigue shared; Typhoid = sparse "rose spots" on trunk only, NOT all-over red spots.
- vs **Urticaria/Allergy**: red spots all over shared; no systemic viral prodrome in allergy.
- Rule: **LITTLE RED SPOTS GENERALIZED OVER BODY + VIRAL PRODROME (appetite loss, exhaustion, headache) = Chicken Pox.**
- #chicken-pox #classifier-no-answer [[differential-dermatology]] [[differential-infectious]]


<!-- 2026-12-17 01:34:20 [01a2835a] -->

<!-- 2026-12-17 — Case #240 — Psoriasis (classifier: correct ✓) -->
## Case #240 — Psoriasis
**Symptoms:** Dry flaky skin prone to infections, extreme joint pain, skin peeling at knees and elbows.
**Correct diagnosis:** Psoriasis

### Pattern / Distinguishing clues
- **SCALY/PEELING SKIN ON EXTENSOR SURFACES (knees, elbows) + JOINT PAIN = Psoriasis.**
- Extensor surface involvement = hallmark of psoriasis (vs eczema = flexor surfaces).
- Joint pain = psoriatic arthritis (comorbidity in ~30% of patients).
- Skin peeling/flaking = psoriatic scale from accelerated keratinocyte turnover.
- Infection proneness = impaired skin barrier from chronic plaques.
- vs **Eczema**: dry/flaky skin shared; Eczema = flexor surfaces, intense pruritus, no thick scale, no arthritis.
- vs **Rheumatoid Arthritis**: joint pain shared; RA = symmetric small joints, no skin plaques.
- vs **Seborrheic Dermatitis**: flaky skin shared; Seborrheic = oily areas (scalp, face), NOT extensor limb surfaces.
- Rule: **FLAKY/PEELING SKIN AT KNEES & ELBOWS + JOINT PAIN = Psoriasis.**
- #psoriasis #classifier-correct [[differential-dermatology]] [[differential-rheumatology]]
