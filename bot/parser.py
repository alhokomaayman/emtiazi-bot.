import re


def parse_questions(text: str):
    lessons = []
    current_lesson = None
    lines = text.splitlines()
    i = 0
    arabic_letters = "أبجد"

    while i < len(lines):
        line = lines[i].strip()

        if not line:
            i += 1
            continue

        if line.startswith("درس:"):
            current_lesson = {
                "lesson": line.split(":", 1)[1].strip(),
                "questions": [],
            }
            lessons.append(current_lesson)
            i += 1
            continue

        if any(line.startswith(x) for x in ("أولًا:", "ثانيًا:", "ثالثًا:", "عامة")):
            i += 1
            continue

        m_tf = re.match(r"^\d+\.\s*(.+?)\s*\(\s*\)\s*$", line)

        if m_tf:
            q_text = m_tf.group(1).strip()
            ans = None
            j = i + 1

            while j < len(lines):
                l = lines[j].strip()

                if l.startswith("الإجابة:"):
                    ans = l.split(":", 1)[1].strip()
                    break

                if re.match(r"^\d+\.", l):
                    break

                j += 1

            if current_lesson is not None and ans is not None:
                correct = 0 if ans == "صح" else 1

                current_lesson["questions"].append({
                    "type": "tf",
                    "q": q_text,
                    "correct": correct,
                })

                i = j + 1
                continue

        m_mcq = re.match(r"^\d+\.\s*(.+)$", line)

        if m_mcq:
            q_text = m_mcq.group(1).strip()

            options = []
            j = i + 1

            while j < len(lines):
                l = lines[j].strip()

                if re.match(r"^[أبجد]\.\s*", l):
                    opt = re.sub(r"^[أبجد]\.\s*", "", l).strip()
                    options.append(opt)
                    j += 1
                else:
                    break

            ans_text = None

            while j < len(lines):
                l = lines[j].strip()

                if l.startswith("الإجابة:"):
                    ans_text = l.split(":", 1)[1].strip()
                    break

                if re.match(r"^\d+\.", l):
                    break

                j += 1

            if current_lesson is not None and options and ans_text:
                first_char = ans_text[0]

                if first_char in arabic_letters:
                    correct_idx = arabic_letters.index(first_char)
                else:
                    correct_idx = 0

                    for idx, opt in enumerate(options):
                        if opt and opt in ans_text:
                            correct_idx = idx
                            break

                current_lesson["questions"].append({
                    "type": "mcq",
                    "q": q_text,
                    "options": options,
                    "correct": correct_idx,
                })

                i = j + 1
                continue

        i += 1

    return lessons
