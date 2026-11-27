# Verificare sau model mai mare?

**Summary (English, AI-assisted translation; the Romanian text is authoritative).**
On an ordinary laptop (Ryzen 7 5825U, 32 GB RAM, no dedicated GPU), does a small local agent (Qwen3 4B) gain more from one harness improvement — evidence-based self-verification with a single retry — or from switching to a larger model of the same family (Qwen3.5 9B)? A 2 × 2 experiment, with 25 short file-reading and calculation tasks checked automatically, without AI judges; 150 runs, each yielding both the baseline and the verified result. We measure success rate and time per success, with symmetric, pre-registered decision rules. *Status: audited, piloted and frozen (tag v1.0-inghetat); main run pending.*

---

## Despre ce este

Pornim de la un model mic (4B) cu un agent simplu. Ce aduce mai mult: o verificare a răspunsului pe dovezi, cu o singură reîncercare, sau trecerea la un model de 9B din aceeași familie? Și cu ce cost în timp?

Experimentul rulează local, în LM Studio, pe un laptop obișnuit. Folosește 25 de sarcini scurte: navigare între fișiere, calcule și răspunsuri cu citare. Fiecare răspuns este verificat automat, fără evaluatori AI. Regulile de decizie sunt fixate înainte de rulare și sunt simetrice.

- Protocolul complet: [PROTOCOL.md](PROTOCOL.md)
- Stare: **auditat, pilotat și înghețat (tag `v1.0-inghetat`); rularea principală urmează**

## Cum se rulează (Windows, PowerShell)

Ai nevoie de Python 3.10+ și LM Studio cu serverul local pornit (port 1234). Nu sunt necesare biblioteci externe. Toate comenzile se dau din folderul repo-ului.

```powershell
# 1. Testele automate (fără LM Studio) – trebuie să treacă înainte de pilot
python -m unittest discover -s scripts -p "test_*.py"

# 2. Pilotul (50 de rulări, nu intră în analiză) și rezumatul lui
python scripts\ruleaza.py --faza pilot
python scripts\analiza.py --pilot

# 3. Înghețarea (o singură dată, după corectura unică) – apoi tag Git v1.0-inghetat
python scripts\verifica.py hash --scrie

# 4. Rularea principală, pe sesiuni (se reia automat de unde a rămas)
python scripts\verifica.py hash
python scripts\ruleaza.py --faza principal

# 5. Analiza – o singură dată, după ce planul este complet
python scripts\analiza.py
```

Atenție la PowerShell: un click în fereastră (QuickEdit) pune rularea pe pauză până apeși o tastă. O sesiune se oprește în siguranță cu Ctrl+C; rularea în curs se reface la sesiunea următoare, cu același seed.

## Autor și mod de lucru

Ovidiu Boticiu, cercetare independentă **asistată de AI**. Întrebarea, deciziile și rularea sunt ale autorului. Claude a construit protocolul, codul și analiza, iar auditul unic, înainte de rulare, este făcut de ChatGPT/Codex.

Agentul de bază (`scripts/agent_v0_1_original.py`) este o copie fidelă a agentului v0.1 al autorului, dintr-un proiect anterior. Este inclus integral, ca experimentul să poată fi reprodus doar din acest repo.
