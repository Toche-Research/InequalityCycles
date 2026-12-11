# Party control of the US federal government, 1945 to 2027

Built by Claude on 9 December 2026 from the following pages, read that day.

`presidents.csv`: each President from Harry S. Truman, with his party (D or R) and his dates in office.
- Dates in office: National Archives, "US Presidents in the Census Records",
  https://www.archives.gov/research/census/presidents. The current term (Donald Trump, from 20 January 2025) is open.
- Party: Encyclopaedia Britannica, "Presidents of the United States",
  https://britannica.com/topic/presidents-of-the-United-States-2226856 (the copy read lists Presidents up to Joe
  Biden; the second term of Donald Trump is Republican like the first).

`congress_control.csv`: the majority party of each chamber, one row per Congress from the 80th (1947) to the 119th
(2025-2027), with the seats of the majority and of the minority at the start of the Congress.
- House: Office of the Historian of the House, "Party Divisions of the House of Representatives, 1789 to Present",
  https://history.house.gov/Institution/Party-Divisions/Party-Divisions/. The House did not change hands within a
  Congress in this period.
- Senate: United States Senate, "Party Division", https://www.senate.gov/about/parties-leadership/party-division.htm.
  The Senate changed hands within two Congresses, recorded as separate rows:
  - 107th: Democratic from 3 to 20 January 2001 (50-50, Vice President Gore), Republican from 20 January to 6 June
    2001 (50-50, Vice President Cheney), Democratic from 6 June 2001 (Jim Jeffords became an Independent and
    caucused with the Democrats).
  - 117th: Republican from 3 to 20 January 2021 (51 Republicans, 46 Democrats, 2 Independents, one Georgia seat
    vacant), Democratic from 20 January 2021, when the winners of the Georgia runoffs were seated (50-50 with the two
    Independents, Vice President Harris).
  - Rows where the majority does not have more seats than the minority carry a note saying how the majority was
    formed (84th, 107th, 110th, 117th, 118th); `party_control.py` checks that each such row has one.

A President's term begins on 20 January and a Congress on 3 January (since 1937 and 1935).
