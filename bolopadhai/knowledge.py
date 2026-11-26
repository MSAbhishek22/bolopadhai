"""Local grounded knowledge bank — the stand-in reasoner.

Used ONLY while Evon v3.3 has no confirmed endpoint / no key.
Every answer built from here is labelled `source: local-knowledge`
in the API response and in the UI, so it is never presented as a
Gnani model answer. Keep entries short, Hinglish, exam-useful.
Add entries; never invent a citation, a scheme, or a fact.
"""
# key -> (match keywords, Hinglish answer)
ENTRIES = [
    (("second law", "thermodynamics", "entropy", "dusra niyam"),
     "Thermodynamics ka Second Law — Hinglish mein: energy hamesha "
     "organised se disorganised ki taraf behti hai, isiliye entropy "
     "badhti hai. Example: garam chai apne aap thandi hoti hai, thandi "
     "chai apne aap garam nahi hoti. Exam line: 'Heat naturally flows "
     "from hot to cold, never the reverse without external work.'"),
    (("normalization", "normalisation", "dbms", "1nf", "2nf", "3nf"),
     "DBMS Normalization — data ko aise organise karo ki redundancy "
     "khatam ho. 1NF: har cell mein ek hi value. 2NF: partial dependency "
     "hatao. 3NF: transitive dependency hatao. Example: student ka naam "
     "har row mein likhne ke bajay ek baar Student table mein rakho, "
     "baaki jagah sirf roll number use karo."),
    (("deadlock", "operating system", "os ", "mutex", "semaphore"),
     "Deadlock — jab do processes ek dusre ka resource pakad ke baithe "
     "hon aur koi aage na badh sake. 4 conditions: mutual exclusion, "
     "hold-and-wait, no preemption, circular wait. Example: A ke paas "
     "printer, B ke paas scanner — A ko scanner chahiye, B ko printer, "
     "dono wait karte rahenge. Fix: ek condition tod do, jaise resource "
     "ordering ya timeout."),
    (("oop", "inheritance", "polymorphism", "class", "object"),
     "OOP ke 4 pillars: Encapsulation — data + methods ek class mein "
     "band karo. Inheritance — child class parent ki properties le leti "
     "hai. Polymorphism — ek hi method alag-alag roop mein kaam kare. "
     "Abstraction — sirf zaroori cheez dikhao, detail chhupao. Example: "
     "Vehicle parent, Car aur Bike child — dono ka start() alag tareeke "
     "se kaam karta hai."),
    (("binary search", "sorting", "time complexity", "big o"),
     "Binary Search — sirf sorted array par chalta hai. Beech wala "
     "element dekho: target chhota hai to left half, bada hai to right "
     "half — har step mein aadha data khatam. Time complexity O(log n). "
     "Example: dictionary mein shabd dhoondhna — beech se kholo, phir "
     "aadha hissa chhodo, repeat karo."),
    (("newton", "laws of motion", "force"),
     "Newton's Laws — Hinglish mein: 1) Pehla: koi cheez apni state "
     "nahi badalti jab tak bahari force na lage — jaise chalti bus "
     "rukte hi tum aage jhukte ho. 2) Dusra: Force = mass x "
     "acceleration. 3) Teesra: har action ka equal aur opposite "
     "reaction hota hai — rocket neeche gas dhakelta hai, upar uthta hai."),
]

FALLBACK = (
    "Ye doubt mere local notes mein nahi mila — isliye main iska "
    "pakka jawab abhi nahi de raha. Mere notes mein abhi 6 topics hain: "
    "Thermodynamics, DBMS Normalization, Deadlock, OOP, Binary Search "
    "aur Newton's Laws. Aap doubt ko thoda aur detail mein likho — "
    "jaise subject aur topic ka naam — aur ek tip: topic ko teen hisso "
    "mein todo — definition, ek example, ek exam line — aur har hisse "
    "ko apni awaaz mein bolke samjhao."
)


def find_answer(question):
    q = (question or "").lower()
    for keywords, answer in ENTRIES:
        if any(k in q for k in keywords):
            return answer
    return None
