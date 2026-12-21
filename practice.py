import re

def starter(track,text,history):
    q=text.lower().strip(' .?!')
    prev=next((x['content'] for x in reversed(history) if x['role']=='assistant'),'')
    hint=q in ('hint','give me one hint, no solution','give me a hint')
    solution=q in ('show solution','solution','answer','show answer','explain the answer')
    if track=='DSA':
        if 'reserve' in q and 'resize' in q and not ('quiz' in q or 'hint' in q or 'code' in q) and len(q)<80:
            return """## Storage vs live elements
reserve(n) asks for space for at least n elements. It leaves size unchanged. resize(n) changes the number of live elements to n.
```cpp
vector<int> v{4, 8};
v.reserve(5);  // size 2, capacity >= 5
v.resize(5);   // 4, 8, 0, 0, 0
v.resize(1);   // 4
```
Only three zeros were added because two elements already existed. Shrinking the size does not reduce capacity.

Your turn • After the final line, is v[1] safe to read?

Notes • Day-04-DSA.md · Reserve and resize"""
        if 'v.reserve(10)' in prev or 'reserve(10) hint' in prev:
            if hint:return 'reserve(10) hint • Count the two starting values. Which line actually inserts another value? Capacity is a lower bound here.'
            if solution or (len(q)<65 and re.search(r'\b(3|10|three|ten)\b',q)):
                return """## Check your prediction
Size is 3. Capacity is at least 10, not necessarily exactly 10.
Start with [4, 8]. reserve(10) leaves the size at 2. push_back(12) adds one value without reallocating.
```cpp
// Final elements
{4, 8, 12}
```
This push takes constant time. What changes if you now call resize(5)?

Notes • Day-04-DSA.md · Reserve and resize"""
    if track=='PostgreSQL':
        if 'quiz' in q and 'alter table' in q and len(q)<50:
            return """CampusStay has 120 existing students.
```sql
ALTER TABLE students ADD COLUMN email VARCHAR(150);
```
What will COUNT(email) return immediately after the change, and why?

Notes • PostgreSQL-Day-03.md · ALTER TABLE"""
        if 'ADD COLUMN email' in prev or 'Nullable column hint' in prev:
            count='COUNT(email)' in prev
            if hint:return 'Nullable column hint • There is no DEFAULT. What represents a missing value?'+(' Does COUNT(email) include missing values?' if count else '')
            if solution or q in ('null','0','zero','empty','120','none','blank','it will be null'):
                return """## Existing rows
Each existing email is NULL. The new column allows missing values and has no default. No students are removed.
```sql
SELECT COUNT(*), COUNT(email) FROM students;
```
COUNT(*) includes every row. COUNT(email) counts only non-NULL emails, so it returns 0 immediately after the change.

Notes • PostgreSQL-Day-03.md · ALTER TABLE"""
    return None
