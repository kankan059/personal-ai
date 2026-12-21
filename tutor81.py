"""Study conversation routing and worked beginner lessons."""
import re
RETRY=r"(?i)didn.?t (?:get|understand)|don.?t (?:get|understand)|confused|simpler|explain again|samaj?h.*(?:nahi|nhi|nehi|nai)|(?:nahi|nehi|nhi).*samaj|phir se|dobara"
QUIZ=r'(?i)quiz me|give me a quiz|ask me a question|quiz lo|test me'
DAY=r'(?i)\bday\s*0*(\d+)\b'
def day(text):
    m=re.search(DAY,text)
    return int(m[1]) if m else None
def lesson(text,history,en):
    again=bool(re.search(RETRY,text))
    quiz=bool(re.search(QUIZ,text))
    if day(text)==1 and re.search(r'(?i)\b(only|short|brief|one sentence|hint|specific)\b',text):return
    context=' '.join(m['content'] for m in history[-8:])
    previous=next((m['content'] for m in reversed(history) if m['role']=='assistant'),'')
    topic=next((m['content'] for m in reversed(history) if m['role']=='user' and not re.search(QUIZ+'|'+RETRY[4:],m['content'])), '')
    first=day(text)==1 and bool(re.fullmatch(r'(?i)[ .!?,]*(?:(?:please|bhai|start|lets|let.s|with|from|the|dsa|cpp|begin|karo|se|shuru|kar|day|01|1|teach|me|lesson|explain|samjhao|aaj|ka|padhao|lecture|quiz|on|in|hinglish|english|c\+\+)[ .!?,]*)+',text)) and not re.search('(?i)array|vector|stack|recursion|complexity|sort|linked|tree|queue|search|summation',text)
    generic=bool(re.fullmatch(r'(?i)(?:hint|show solution|give me one hint, no solution|\d+|solution|answer)[.?! ]*',text))
    if (again or quiz or generic) and not day(text):
        first=day(topic)==1 or 'Day 1 ·' in previous or 'int total =' in previous or (generic and 'int total =' in context)
    vector=bool(re.search(r'(?i)vector|reserve\(',text if not (quiz or again) else topic+' '+previous))
    if quiz and (first or vector):
        count=sum(bool(re.search(QUIZ,m['content'])) for m in history if m['role']=='user')
        if first:
            start=count+2
            code=f'int total = {start};\nfor (int i = 1; i <= {start+1}; ++i) {{\n    total += i;\n}}\nstd::cout << total;'
            task='What will this print? Show the value of `total` after each pass.' if en else 'Output kya hoga? Har round ke baad `total` ki value likho.'
        else:
            code=f'std::vector<int> v{{4, 8}};\nv.reserve({count+7});\nv.push_back(12);'
            task='What is the final size, and what minimum capacity is guaranteed?' if en else 'Final size kya hai? Minimum capacity kitni guaranteed hai?'
        return '## Quick quiz\n\n```cpp\n'+code+'\n```\n\n'+task
    if first and generic:
        if 'hint' in text.lower():return 'Track the starting value, then add each i once.' if en else 'Pehle starting value likho. Har round mein i ek baar jodo.'
        problem=next((m['content'] for m in reversed(history) if m['role']=='assistant' and 'int total =' in m['content']),previous)
        m=re.search(r'int total = (\d+);.*?i <= (\d+)',problem,re.S)
        if m and ('## Quick quiz' in problem or 'Day 1 ·' in problem):
            a,n=map(int,m.groups())
            if 'Day 1 ·' in problem:n=5
            if n>40:return
            expected=a+n*(n+1)//2
            if text.strip().isdigit():
                if int(text)!=expected:return ('Try again. Start at ' if en else 'Ek baar aur try karo. Start karo ')+str(a)+(' and include the last value ' if en else ' se. Last value bhi jodo ')+str(n)+'.'
                return ('Correct! The final total is ' if en else 'Bilkul sahi! Final total hai ')+str(expected)+'.'
            return '## Trace\n\n'+'\n'.join(f'- i = {i} → total = {a+i*(i+1)//2}' for i in range(1,n+1))+'\n\n**Output** '+str(expected)
        return
    if first:
        if again:
            return ('## Day 1 · Think of a jar\n\nStart with an empty jar. Put in one coin, then two more, then three more. You never empty the jar. The number inside it is `total`. The number you add this round is `i`.' if en else '## Day 1 · Ek jar socho\n\nJar khaali hai. Pehle ek coin daalo, phir do aur, phir teen aur. Jar ko beech mein khaali nahi karte. Jar mein ab tak jitne coins hain woh `total` hai. Is round mein jitne daale woh `i` hai.')+('\n\n- 0 + 1 → 1\n- 1 + 2 → 3\n- 3 + 3 → 6\n\n')+('If you now add four coins, how many are in the jar?' if en else 'Ab 4 coins aur daaloge toh jar mein kitne honge?')
        intro=('An algorithm is a precise set of steps for solving a problem. Let’s add the numbers from 1 to 3. We need to remember two different things — the next number to add and the sum so far.\n\nA variable stores a value. `i` holds the current number. `total` starts at zero because we haven’t added anything yet. A loop repeats the addition for each number.' if en else 'Algorithm ka matlab hai kisi problem ko solve karne ke clear steps. Chalo 1 se 3 tak numbers jodte hain. Humein do cheezein yaad rakhni hain — ab kaunsa number jodna hai aur ab tak kitna sum hua hai.\n\nVariable ek value store karta hai. `i` current number hai. `total` zero se shuru hota hai kyunki abhi kuch joda nahi hai. Loop har number ke liye wahi addition repeat karta hai.')
        return '## Day 1 · Algorithms and loops\n\n'+intro+"""

## C++ example

```cpp
#include <iostream>
int main() {
    int total = 0;
    for (int i = 1; i <= 3; ++i) {
        total += i;
    }
    std::cout << total;
}
```

## Dry run

| i | Before | Calculation | After |
| --- | --- | --- | --- |
| 1 | 0 | 0 + 1 | 1 |
| 2 | 1 | 1 + 2 | 3 |
| 3 | 3 | 3 + 3 | 6 |

"""+('`total += i` means `total = total + i`. After each addition, `++i` increases i by one. At 4 the condition fails, so the program prints **6**. Moving `total = 0` inside the loop would erase the previous sum every time.\n\n## Your turn\n\nChange 3 to 5. What gets printed? Try tracing the last two rounds.' if en else '`total += i` ka matlab hai `total = total + i`. Har baar `++i` se i ek badhta hai. 4 par condition false ho jaati hai, isliye output **6** hai. Agar `total = 0` loop ke andar likhoge toh purana sum har baar mit jayega.\n\n## Tumhari baari\n\n3 ki jagah 5 likho. Last do rounds trace karke batao output kya hoga?')
    if again and vector and 'reserve' in context:
        return ('Imagine a bus with space for at least ten people. Only two people are sitting in it. Reserving space adds no passengers. One person boards, so three seats are occupied.' if en else 'Bus mein kam se kam 10 seats hain, par sirf 2 log baithe hain. Seat reserve karne se passenger nahi badhte. Ek aur chadha toh 3 log ho gaye.')+'\n\n```cpp\nstd::vector<int> v{4, 8}; // size 2\nv.reserve(10);           // size 2, capacity >= 10\nv.push_back(12);         // size 3, capacity >= 10\n```\n\n'+('If one more value is added, what changes?' if en else 'Ek aur value daaloge toh kya badlega?')
