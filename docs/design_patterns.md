# Design Patterns

## Singleton
The Singleton pattern ensures a class has exactly one instance and provides a global access point to it. Use it sparingly, for example for a configuration registry or a logger.

## Factory Method
A Factory Method defines an interface for creating an object but lets subclasses decide which class to instantiate. It removes direct constructor calls from client code.

## Strategy
The Strategy pattern encapsulates a family of interchangeable algorithms behind one interface so the algorithm can be swapped at runtime. Use it when you have many conditional branches choosing between behaviours, such as different payment or sorting methods.

## Observer
The Observer pattern lets many subscribers be notified automatically when a subject changes state. Event listeners and publish-subscribe systems are common examples.

## Command
The Command pattern turns a request into an object, which makes it possible to queue operations, log them, and support undo and redo.
