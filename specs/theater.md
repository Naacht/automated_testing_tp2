Scenario: Create a theater
  Given a company user
  When user sends address + theater name
  Then a theater is created

Scenario: Announce a movie session
 Given manager, a movie title, a session, scheduled date
 When Manager can add movie title, a session and scheduled date
 Then the movie is available on the list

Scenario: Cancel a movie session
 Give manager and is_book=True
 When Manager can cancel the session
 Then the session is canceled 