# Software Testing

## Test Pyramid
Write many fast unit tests, fewer integration tests, and only a handful of slow end-to-end tests. This keeps the feedback loop quick while still covering real user journeys.

## Unit Tests
A unit test checks one small piece of logic in isolation. Replace databases and network calls with mocks or fakes so the test is deterministic.

## Test-Driven Development
Test-driven development follows the red, green, refactor cycle. First write a failing test, then write the minimum code to make it pass, then clean up the code while the tests stay green.

## Code Coverage
Coverage measures which lines run during tests. High coverage does not prove quality, but low coverage shows untested risk. Aim for meaningful assertions, not just executed lines.
