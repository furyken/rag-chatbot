# SOLID Principles

## Single Responsibility Principle
A class should have only one reason to change. If a class both formats reports and writes them to disk, split it so each class owns one job.

## Open/Closed Principle
Software entities should be open for extension but closed for modification. Add new behaviour by adding new classes that implement an interface, instead of editing tested code.

## Liskov Substitution Principle
Objects of a subclass must be usable wherever the base class is expected without breaking correctness. A Square that overrides Rectangle's width and height setters in a surprising way violates this principle.

## Interface Segregation Principle
Clients should not be forced to depend on methods they do not use. Prefer several small, focused interfaces over one large interface.

## Dependency Inversion Principle
High-level modules should depend on abstractions, not on concrete low-level modules. Inject dependencies through constructors so they can be replaced in tests.
