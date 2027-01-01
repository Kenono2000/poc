# LearnPython.org — All Python Lessons
**Source:** https://www.learnpython.org/ (27 lessons) + w3schools.com Python tutorials (8 additional topics)

## Table of Contents
| # | Topic | Anchor |
|---|-------|--------|
| 1 | Variables and Types | [#1-variables-and-types](#1-variables-and-types) |
| 2 | Lists | [#2-lists](#2-lists) |
| 3 | Basic Operators | [#3-basic-operators](#3-basic-operators) |
| 4 | String Formatting | [#4-string-formatting](#4-string-formatting) |
| 5 | Basic String Operations | [#5-basic-string-operations](#5-basic-string-operations) |
| 6 | Conditions | [#6-conditions](#6-conditions) |
| 7 | Loops | [#7-loops](#7-loops) |
| 8 | Functions | [#8-functions](#8-functions) |
| 9 | Classes and Objects | [#9-classes-and-objects](#9-classes-and-objects) |
| 10 | Dictionaries | [#10-dictionaries](#10-dictionaries) |
| 11 | Modules and Packages | [#11-modules-and-packages](#11-modules-and-packages) |
| 12 | Input and Output | [#12-input-and-output](#12-input-and-output) |
| 13 | Generators | [#13-generators](#13-generators) |
| 14 | List Comprehensions | [#14-list-comprehensions](#14-list-comprehensions) |
| 15 | Lambda functions | [#15-lambda-functions](#15-lambda-functions) |
| 16 | Multiple Function Arguments | [#16-multiple-function-arguments](#16-multiple-function-arguments) |
| 17 | Regular Expressions | [#17-regular-expressions](#17-regular-expressions) |
| 18 | Exception Handling | [#18-exception-handling](#18-exception-handling) |
| 19 | Sets | [#19-sets](#19-sets) |
| 20 | Serialization | [#20-serialization](#20-serialization) |
| 21 | Partial functions | [#21-partial-functions](#21-partial-functions) |
| 22 | Code Introspection | [#22-code-introspection](#22-code-introspection) |
| 23 | Closures | [#23-closures](#23-closures) |
| 24 | Decorators | [#24-decorators](#24-decorators) |
| 25 | Map, Filter, Reduce | [#25-map-filter-reduce](#25-map-filter-reduce) |
| 26 | Python Casting (Type Conversion) | [#26-python-casting-type-conversion](#26-python-casting-type-conversion) |
| 27 | Python File Handling | [#27-python-file-handling](#27-python-file-handling) |
| 28 | Python Dates (datetime) | [#28-python-dates-datetime](#28-python-dates-datetime) |
| 29 | Python JSON | [#29-python-json](#29-python-json) |
| 30 | Python PIP | [#30-python-pip](#30-python-pip) |
| 31 | Python Class Inheritance | [#31-python-class-inheritance](#31-python-class-inheritance) |
| 32 | Python Iterators | [#32-python-iterators](#32-python-iterators) |
| 33 | Python Scope | [#33-python-scope](#33-python-scope) |
| 34 | General Catches, Tips, Hints, and Common Findings | [#34-general-catches-tips-hints-and-common-findings](#34-general-catches-tips-hints-and-common-findings) |

**Index:** [1. Variables and Types](#1-variables-and-types) | [2. Lists](#2-lists) | [3. Basic Operators](#3-basic-operators) | [4. String Formatting](#4-string-formatting) | [5. Basic String Operations](#5-basic-string-operations) | [6. Conditions](#6-conditions) | [7. Loops](#7-loops) | [8. Functions](#8-functions) | [9. Classes and Objects](#9-classes-and-objects) | [10. Dictionaries](#10-dictionaries) | [11. Modules and Packages](#11-modules-and-packages) | [12. Input and Output](#12-input-and-output) | [13. Generators](#13-generators) | [14. List Comprehensions](#14-list-comprehensions) | [15. Lambda functions](#15-lambda-functions) | [16. Multiple Function Arguments](#16-multiple-function-arguments) | [17. Regular Expressions](#17-regular-expressions) | [18. Exception Handling](#18-exception-handling) | [19. Sets](#19-sets) | [20. Serialization](#20-serialization) | [21. Partial functions](#21-partial-functions) | [22. Code Introspection](#22-code-introspection) | [23. Closures](#23-closures) | [24. Decorators](#24-decorators) | [25. Map, Filter, Reduce](#25-map-filter-reduce) | [26. Python Casting (Type Conversion)](#26-python-casting-type-conversion) | [27. Python File Handling](#27-python-file-handling) | [28. Python Dates (datetime)](#28-python-dates-datetime) | [29. Python JSON](#29-python-json) | [30. Python PIP](#30-python-pip) | [31. Python Class Inheritance](#31-python-class-inheritance) | [32. Python Iterators](#32-python-iterators) | [33. Python Scope](#33-python-scope) | [34. General Catches, Tips, Hints, and Common Findings](#34-general-catches-tips-hints-and-common-findings)
## 1. Variables and Types
**URL:** https://www.learnpython.org/en/Variables_and_Types
Python is completely object oriented, and not "statically typed". You do not need to declare variables before using them, or declare their type. Every variable in Python is an object. This tutorial will go over a few basic types of variables.
#### Numbers
Python supports two types of numbers - integers(whole numbers) and floating point numbers(decimals). (It also supports complex numbers, which will not be explained in this tutorial). To define an integer, use the following syntax:
```python
myint = 7
print(myint)
```
To define a floating point number, you may use one of the following notations:
```python
myfloat = 7.0
print(myfloat)
myfloat = float(7)
print(myfloat)
```
#### Strings
Strings are defined either with a single quote or a double quotes.
```python
mystring = 'hello'
print(mystring)
mystring = "hello"
print(mystring)
```
The difference between the two is that using double quotes makes it easy to include apostrophes (whereas these would terminate the string if using single quotes)
```python
mystring = "Don't worry about apostrophes"
print(mystring)
```
Python also supports escape sequences (`\n`, `\\`) and raw/Unicode strings (see Python docs). Simple operators can be executed on numbers and strings:
```python
one = 1
two = 2
three = one + two
print(three)
hello = "hello"
world = "world"
helloworld = hello + " " + world
print(helloworld)
```
Assignments can be done on more than one variable "simultaneously" on the same line like this
```python
a, b = 3, 4
print(a, b)
```
Mixing operators between numbers and strings is not supported:
```python
# This will not work!
one = 1
two = 2
hello = "hello"
print(one + two + hello)
```
## 2. Lists
**URL:** https://www.learnpython.org/en/Lists
- Lists are very similar to arrays.
- They can contain any type of variable, and they can contain as many variables as you wish.
- Lists can also be iterated over in a very simple manner.
- Here is an example of how to build a list.
```python
mylist = []
mylist.append(1)
mylist.append(2)
mylist.append(3)
print(mylist[0]) # prints 1
print(mylist[1]) # prints 2
print(mylist[2]) # prints 3
# prints out 1,2,3
for x in mylist:
    print(x)
```
Accessing an index which does not exist generates an exception (an error).
```python
mylist = [1,2,3]
print(mylist[10])
```
## 3. Basic Operators
**URL:** https://www.learnpython.org/en/Basic_Operators
This section explains how to use basic operators in Python.
#### Arithmetic Operators
Just as any other programming languages, the addition, subtraction, multiplication, and division operators can be used with numbers.
```python
number = 1 + 2 * 3 / 4.0
print(number)
```
Try to predict what the answer will be.  Does python follow order of operations? Another operator available is the modulo (%) operator, which returns the integer remainder of the division. dividend % divisor = remainder.
```python
remainder = 11 % 3
print(remainder)
```
Using two multiplication symbols makes a power relationship.
```python
squared = 7 ** 2
cubed = 2 ** 3
print(squared)
print(cubed)
```
#### Using Operators with Strings
Python supports concatenating strings using the addition operator:
```python
helloworld = "hello" + " " + "world"
print(helloworld)
```
Python also supports multiplying strings to form a string with a repeating sequence:
```python
lotsofhellos = "hello" * 10
print(lotsofhellos)
```
#### Using Operators with Lists
Lists can be joined with the addition operators:
```python
even_numbers = [2,4,6,8]
odd_numbers = [1,3,5,7]
all_numbers = odd_numbers + even_numbers
print(all_numbers)
```
Just as in strings, Python supports forming new lists with a repeating sequence using the multiplication operator:
```python
print([1,2,3] * 3)
```
## 4. String Formatting
**URL:** https://www.learnpython.org/en/String_Formatting
Modern Python prefers f-strings (`f"{var}"`), introduced in Python 3.6. They are more readable and concise than the older `%` operator and `.format()` method. Let's say you have a variable called "name" with your user name in it, and you would then like to print a greeting to that user:
```python
# This prints out "Hello, John!"
name = "John"
print(f"Hello, {name}!")
```
To use two or more variables, simply include them directly in the f-string:
```python
# This prints out "John is 23 years old."
name = "John"
age = 23
print(f"{name} is {age} years old.")
```
Any object which is not a string can be formatted inside an f-string as well — Python calls `str()` on it automatically:
```python
# This prints out: A list: [1, 2, 3]
mylist = [1,2,3]
print(f"A list: {mylist}")
```
The older `%` operator still works and formats a tuple of variables using specifiers like `%s` (string) and `%d` (int):
```python
print("Hello, %s!" % name)
print("%s is %d years old." % (name, age))
```
Here are some basic argument specifiers you should know: `%s - String (or any object with a string representation, like numbers)` `%d - Integers` `%f - Floating point numbers` `%.f - Floating point numbers with a fixed amount of digits to the right of the dot.` `%x/%X - Integers in hex representation (lowercase/uppercase)`
## 5. Basic String Operations
**URL:** https://www.learnpython.org/en/Basic_String_Operations
Strings are bits of text. They can be defined as anything between quotes:
```python
astring = "Hello world!"
astring2 = 'Hello world!'
```
- As you can see, the first thing you learned was printing a simple sentence.
- This sentence was stored by Python as a string.
- However, instead of immediately printing strings out, we will explore the various things you can do to them.
- You can also use single quotes to assign a string.
- However, you will face problems if the value to be assigned itself contains single quotes.
- For example to assign the string in these bracket(single quotes are ' ') you need to use double quotes only like this
```python
astring = "Hello world!"
print("single quotes are ' '")
print(len(astring))
```
That prints out 12, because "Hello world!" is 12 characters long, including punctuation and spaces.
```python
astring = "Hello world!"
print(astring.index("o"))
```
- That prints out 4, because the location of the first occurrence of the letter "o" is 4 characters away from the first character.
- Notice how there are actually two o's in the phrase - this method only recognizes the first.
- But why didn't it print out 5?
- Isn't "o" the fifth character in the string?
- To make things more simple, Python (and most other programming languages) start things at 0 instead of 1.
- So the index of "o" is 4.
```python
astring = "Hello world!"
print(astring.count("l"))
```
For those of you using silly fonts, that is a lowercase L, not a number one. This counts the number of l's in the string. Therefore, it should print 3.
```python
astring = "Hello world!"
print(astring[3:7])
```
This prints a slice of the string, starting at index 3, and ending at index 6. But why 6 and not 7? Again, most programming languages do this - it makes doing math inside those brackets easier.
- If you just have one number in the brackets, it will give you the single character at that index.
- If you leave out the first number but keep the colon, it will give you a slice from the start to the number you left in.
- If you leave out the second number, it will give you a slice from the first number to the end.
You can even put negative numbers inside the brackets. They are an easy way of starting at the end of the string instead of the beginning. This way, -3 means "3rd character from the end".
```python
astring = "Hello world!"
print(astring[3:7:2])
```
This prints the characters of string from 3 to 7 skipping one character. This is extended slice syntax. The general form is [start:stop:step].
```python
astring = "Hello world!"
print(astring[3:7])
print(astring[3:7:1])
```
Note that both of them produce same output There is no function like strrev in C to reverse a string. But with the above mentioned type of slice syntax you can easily reverse a string like this
```python
astring = "Hello world!"
print(astring[::-1])
```
This
```python
astring = "Hello world!"
print(astring.upper())
print(astring.lower())
```
These make a new string with all letters converted to uppercase and lowercase, respectively.
```python
astring = "Hello world!"
print(astring.startswith("Hello"))
print(astring.endswith("asdfasdfasdf"))
```
- This is used to determine whether the string starts with something or ends with something, respectively.
- The first one will print True, as the string starts with "Hello".
- The second one will print False, as the string certainly does not end with "asdfasdfasdf".
```python
astring = "Hello world!"
afewwords = astring.split(" ")
```
This splits the string into a bunch of strings grouped together in a list. Since this example splits at a space, the first item in the list will be "Hello", and the second will be "world!".
## 6. Conditions
**URL:** https://www.learnpython.org/en/Conditions
```mermaid
%%{init: {'flowchart': {'nodeSpacing': 15, 'rankSpacing': 25, 'padding': 8}}}%%
flowchart LR
    Start["Condition"] -->|"True"| Body["Execute Block"] --> Next["Next / Loop"]
    Start -->|"False"| Elif["elif / else"] --> Next
```
Python uses boolean logic to evaluate conditions. The boolean values True and False are returned when an expression is compared or evaluated. For example:
```python
x = 2
print(x == 2) # prints out True
print(x == 3) # prints out False
print(x < 3) # prints out True
```
- Notice that variable assignment is done using a single equals operator "=", whereas comparison between two variables is done using the double equals operator "==".
- The "not equals" operator is marked as "!=".
#### Boolean operators
The "and" and "or" boolean operators allow building complex boolean expressions, for example:
```python
name = "John"
age = 23
if name == "John" and age == 23:
    print("Your name is John, and you are also 23 years old.")
if name == "John" or name == "Rick":
    print("Your name is either John or Rick.")
```
#### The in operator
The "in" operator could be used to check if a specified object exists within an iterable object container, such as a list:
```python
name = "John"
if name in ["John", "Rick"]:
    print("Your name is either John or Rick.")
```
- Python uses indentation to define code blocks, instead of brackets.
- The standard Python indentation is 4 spaces, although tabs and any other space size will work, as long as it is consistent.
- Notice that code blocks do not need any termination.
Here is an example for using Python's "if" statement using code blocks:
```python
statement = False
another_statement = True
if statement is True:
    # do something
    pass
elif another_statement is True: # else if
    # do something else
    pass
else:
    # do another thing
    pass
```
For example:
```python
x = 2
if x == 2:
    print("x equals two!")
else:
    print("x does not equal to two.")
```
A statement is evaulated as true if one of the following is correct:
1. The "True" boolean variable is given, or calculated using an expression, such as an arithmetic comparison.
2. An object which is not considered "empty" is passed.
Here are some examples for objects which are considered as empty:
1. An empty string: ""
2. An empty list: []
3. The number zero: 0
4. The false boolean variable: False
#### The is operator
Unlike the double equals operator "==", the "is" operator does not match the values of the variables, but the instances themselves. For example:
```python
x = [1,2,3]
y = [1,2,3]
print(x == y) # Prints out True
print(x is y) # Prints out False
```
#### The not operator
Using "not" before a boolean expression inverts it:
```python
print(not False) # Prints out True
print((not False) == (False)) # Prints out False
```
## 7. Loops
**URL:** https://www.learnpython.org/en/Loops
There are two types of loops in Python, for and while.
#### The for loop
For loops iterate over a given sequence. Here is an example:
```python
primes = [2, 3, 5, 7]
for prime in primes:
    print(prime)
```
- For loops can iterate over a sequence of numbers using the "range" function.
- In Python 3, `range` returns a range object (a lazy sequence), not a list — it's memory efficient like Python 2's `xrange`.
- Note that the range function is zero based.
```python
# Prints out the numbers 0,1,2,3,4
for x in range(5):
    print(x)
# Prints out 3,4,5
for x in range(3, 6):
    print(x)
# Prints out 3,5,7
for x in range(3, 8, 2):
    print(x)
```
#### while loops
While loops repeat as long as a certain boolean condition is met. For example:
```python
# Prints out 0,1,2,3,4
count = 0
while count < 5:
    print(count)
    count += 1  # This is the same as count = count + 1
```
#### break and continue statements
**break** is used to exit a for loop or a while loop, whereas **continue** is used to skip the current block, and return to the "for" or "while" statement. A few examples:
```python
# Prints out 0,1,2,3,4
count = 0
while True:
    print(count)
    count += 1
    if count >= 5:
        break
# Prints out only odd numbers - 1,3,5,7,9
for x in range(10):
    # Check if x is even
    if x % 2 == 0:
        continue
    print(x)
```
#### Can we use else clause for loops?
- Unlike languages like C,CPP..
- we can use **else** for loops.
- When the loop condition of "for" or "while" statement fails then code part in "else" is executed.
- If a **break** statement is executed inside the for loop then the "else" part is skipped.
Note that the "else" part is executed even if there is a **continue** statement. Here are a few examples:
```python
# Prints out 0,1,2,3,4 and then it prints "count value reached 5"
count=0
while(count<5):
    print(count)
    count +=1
else:
    print("count value reached %d" %(count))
# Prints out 1,2,3,4
for i in range(1, 10):
    if(i%5==0):
        break
    print(i)
else:
    print("this is not printed because for loop is terminated because of break but not due to fail in condition")
```
## 8. Functions
**URL:** https://www.learnpython.org/en/Functions
#### What are Functions?
- Functions are a convenient way to divide your code into useful blocks, allowing us to order our code, make it more readable, reuse it and save some time.
- Also functions are a key way to define interfaces so programmers can share their code.
#### How do you write functions in Python?
As we have seen on previous tutorials, Python makes use of blocks. A block is a area of code of written in the format of:
```python
block_head:
    1st block line
    2nd block line
    ...
```
Where a block line is more Python code (even another block), and the block head is of the following format: block_keyword block_name(argument1,argument2, ...) Block keywords you already know are "if", "for", and "while". Functions in python are defined using the block keyword "def", followed with the function's name as the block's name. For example:
```python
def my_function():
    print("Hello From My Function!")
```
Functions may also receive arguments (variables passed from the caller to the function). For example:
```python
def my_function_with_args(username, greeting):
    print("Hello, %s , From My Function!, I wish you %s"%(username, greeting))
```
Functions may return a value to the caller, using the keyword- 'return' . For example:
```python
def sum_two_numbers(a, b):
    return a + b
```
#### How do you call functions in Python?
Simply write the function's name followed by (), placing any required arguments within the brackets. For example, lets call the functions written above (in the previous example):
```python
# Define our 3 functions
def my_function():
    print("Hello From My Function!")
def my_function_with_args(username, greeting):
    print("Hello, %s, From My Function!, I wish you %s"%(username, greeting))
def sum_two_numbers(a, b):
    return a + b
# print(a simple greeting)
my_function()
#prints - "Hello, John Doe, From My Function!, I wish you a great year!"
my_function_with_args("John Doe", "a great year!")
# after this line x will hold the value 3!
x = sum_two_numbers(1,2)
```
## 9. Classes and Objects
**URL:** https://www.learnpython.org/en/Classes_and_Objects
Objects are an encapsulation of variables and functions into a single entity. Objects get their variables and functions from classes. Classes are essentially a template to create your objects. A very basic class would look something like this:
```python
class MyClass:
    variable = "blah"
    def function(self):
        print("This is a message inside the class.")
```
We'll explain why you have to include that "self" as a parameter a little bit later.  First, to assign the above class(template) to an object you would do the following:
```python
class MyClass:
    variable = "blah"
    def function(self):
        print("This is a message inside the class.")
myobjectx = MyClass()
```
Now the variable "myobjectx" holds an object of the class "MyClass" that contains the variable and the function defined within the class called "MyClass".
#### Accessing Object Variables
To access the variable inside of the newly created object "myobjectx" you would do the following:
```python
class MyClass:
    variable = "blah"
    def function(self):
        print("This is a message inside the class.")
myobjectx = MyClass()
myobjectx.variable
```
So for instance the below would output the string "blah":
```python
class MyClass:
    variable = "blah"
    def function(self):
        print("This is a message inside the class.")
myobjectx = MyClass()
print(myobjectx.variable)
```
- You can create multiple different objects that are of the same class(have the same variables and functions defined).
- However, each object contains independent copies of the variables defined in the class.
- For instance, if we were to define another object with the "MyClass" class and then change the string in the variable above:
```python
class MyClass:
    variable = "blah"
    def function(self):
        print("This is a message inside the class.")
myobjectx = MyClass()
myobjecty = MyClass()
myobjecty.variable = "yackity"
# Then print out both values
print(myobjectx.variable)
print(myobjecty.variable)
```
#### Accessing Object Functions
To access a function inside of an object you use notation similar to accessing a variable:
```python
class MyClass:
    variable = "blah"
    def function(self):
        print("This is a message inside the class.")
myobjectx = MyClass()
myobjectx.function()
```
The above would print out the message, "This is a message inside the class."
#### init
The `__init__()` function, is a special function that is called when the class is being initiated. It's used for assigning values in a class.
```python
class NumberHolder:
   def __init__(self, number):
       self.number = number
   def returnNumber(self):
       return self.number
var = NumberHolder(7)
print(var.returnNumber()) #Prints '7'
```
## 10. Dictionaries
**URL:** https://www.learnpython.org/en/Dictionaries
- A dictionary is a data type similar to arrays, but works with keys and values instead of indexes.
- Each value stored in a dictionary can be accessed using a key, which is any type of object (a string, a number, a list, etc.) instead of using its index to address it.
For example, a database of phone numbers could be stored using a dictionary like this:
```python
phonebook = {}
phonebook["John"] = 938477566
phonebook["Jack"] = 938377264
phonebook["Jill"] = 947662781
print(phonebook)
```
Alternatively, a dictionary can be initialized with the same values in the following notation:
```python
phonebook = {
    "John" : 938477566,
    "Jack" : 938377264,
    "Jill" : 947662781
}
print(phonebook)
```
#### Iterating over dictionaries
- Dictionaries can be iterated over, just like a list.
- Since Python 3.7, dictionaries maintain insertion order — keys are remembered in the order they were first inserted.
- To iterate over key value pairs, use the following syntax:
```python
phonebook = {"John" : 938477566,"Jack" : 938377264,"Jill" : 947662781}
for name, number in phonebook.items():
    print("Phone number of %s is %d" % (name, number))
```
#### Removing a value
To remove a specified index, use either one of the following notations:
```python
phonebook = {
   "John" : 938477566,
   "Jack" : 938377264,
   "Jill" : 947662781
}
del phonebook["John"]
print(phonebook)
```
or:
```python
phonebook = {
   "John" : 938477566,
   "Jack" : 938377264,
   "Jill" : 947662781
}
phonebook.pop("John")
print(phonebook)
```
## 11. Modules and Packages
**URL:** https://www.learnpython.org/en/Modules_and_Packages
In programming, a module is a file with specific functionality. For example, one module may handle game logic while another handles rendering. Each module is a separate `.py` file that can be edited independently.
#### Writing modules
Modules in Python are just Python files with a .py extension. The name of the module is the same as the file name. A Python module can have a set of functions, classes, or variables defined and implemented. The example above includes two files: mygame/
- mygame/game.py
- mygame/draw.py
The Python script `game.py` uses `draw_game` from `draw.py` (the `draw` module). Modules are imported with the `import` command:
```python
# game.py
# import the draw module
import draw
def play_game():
    ...
def main():
    result = play_game()
    draw.draw_game(result)
# this means that if this script is executed, then
# main() will be executed
if __name__ == '__main__':
    main()
```
The `draw` module may look something like this:
```python
# draw.py
def draw_game():
    ...
def clear_screen(screen):
    ...
```
The `game` module imports `draw`, letting it call `draw.draw_game()` via the dot operator.
- When the `import draw` directive runs, the Python interpreter looks for a file in the directory in which the script was executed with the module name and a `.py` suffix.
- In this case it will look for `draw.py`.
- If it is found, it will be imported.
- If it's not found, it will continue looking for built-in modules.
You may have noticed that when importing a module, a `.pyc` file is created. This is a compiled Python file.
- Python compiles files into Python bytecode so that it won't have to parse the files each time modules are loaded.
- If a `.pyc` file exists, it gets loaded instead of the `.py` file.
- This process is transparent to the user.
#### Importing module objects to the current namespace
A namespace is a system where every object is named and can be accessed in Python. We import the function `draw_game` into the main script's namespace by using the `from` command.
```python
# game.py
# import the draw module
from draw import draw_game
def main():
    result = play_game()
    draw_game(result)
```
You may have noticed that in this example, the name of the module does not precede `draw_game`, because we've specified the module name using the `import` command.
- The advantages of this notation is that you don't have to reference the module over and over.
- However, a namespace cannot have two objects with the same name, so the `import` command may replace an existing object in the namespace.
#### Importing all objects from a module
You can use the `import *` command to import all the objects in a module like this:
```python
# game.py
# import the draw module
from draw import *
def main():
    result = play_game()
    draw_game(result)
```
This might be a bit risky as changes in the module may affect the module which imports it, but it is shorter, and doesn't require you to specify every object you want to import from the module.
#### Custom import name
Modules may be loaded under any name you want. This is useful when importing a module conditionally to use the same name in the rest of the code. For example, if you have two `draw` modules with slighty different names, you may do the following:
```python
# game.py
# import the draw module
if visual_mode:
    # in visual mode, we draw using graphics
    import draw_visual as draw
else:
    # in textual mode, we print out text
    import draw_textual as draw
def main():
    result = play_game()
    # this can either be visual or textual depending on visual_mode
    draw.draw_game(result)
```
#### Module initialization
- The first time a module is loaded into a running Python script, it is initialized by executing the code in the module once.
- If another module in your code imports the same module again, it will not be loaded again, so local variables inside the module act as a "singleton," meaning they are initialized only once.
You can then use this to initialize objects. For example:
```python
# draw.py
def draw_game():
    # when clearing the screen we can use the main screen object initialized in this module
    clear_screen(main_screen)
    ...
def clear_screen(screen):
    ...
class Screen:
    ...
# initialize main_screen as a singleton
main_screen = Screen()
```
#### Extending module load path
There are a couple of ways to tell the Python interpreter where to look for modules, aside from the default local directory and built-in modules. You can use the environment variable `PYTHONPATH` to specify additional directories to look for modules like this:
```python
PYTHONPATH=/foo python game.py
```
This executes `game.py`, and enables the script to load modules from the `foo` directory, as well as the local directory. You may also use the `sys.path.append` function. Execute it *before* running the `import` command:
```python
sys.path.append("/foo")
```
Now the `foo` directory has been added to the list of paths where modules are looked for.
#### Exploring built-in modules
Check out the full list of built-in modules in the Python standard library here. Two very important functions come in handy when exploring modules in Python - the `dir` and `help` functions. To import the module `urllib.request`, which enables us to create read data from URLs, we `import` the module:
```python
# import the library
import urllib.request
# use it
urllib.request.urlopen(...)
```
We can look for which functions are implemented in each module by using the `dir` function:
```python
>>> import urllib
>>> dir(urllib)
['ContentTooShortError', 'FancyURLopener', 'MAXFTPCACHE', 'URLopener', '__all__', '__builtins__',
'__doc__', '__file__', '__name__', '__package__', '__version__', '_ftperrors', '_get_proxies',
'_get_proxy_settings', '_have_ssl', '_hexdig', '_hextochr', '_hostprog', '_is_unicode', '_localhost',
'_noheaders', '_nportprog', '_passwdprog', '_portprog', '_queryprog', '_safe_map', '_safe_quoters',
'_tagprog', '_thishost', '_typeprog', '_urlopener', '_userprog', '_valueprog', 'addbase', 'addclosehook',
'addinfo', 'addinfourl', 'always_safe', 'basejoin', 'c', 'ftpcache', 'ftperrors', 'ftpwrapper', 'getproxies',
'getproxies_environment', 'getproxies_macosx_sysconf', 'i', 'localhost', 'main', 'noheaders', 'os',
'pathname2url', 'proxy_bypass', 'proxy_bypass_environment', 'proxy_bypass_macosx_sysconf', 'quote',
'quote_plus', 'reporthook', 'socket', 'splitattr', 'splithost', 'splitnport', 'splitpasswd', 'splitport',
'splitquery', 'splittag', 'splittype', 'splituser', 'splitvalue', 'ssl', 'string', 'sys', 'test', 'test1',
'thishost', 'time', 'toBytes', 'unquote', 'unquote_plus', 'unwrap', 'url2pathname', 'urlcleanup', 'urlencode',
'urlopen', 'urlretrieve']
```
When we find the function in the module we want to use, we can read more about it with the `help` function, using the Python interpreter:
```python
help(urllib.request.urlopen)
```
#### Writing packages
Packages are namespaces containing multiple packages and modules. They're just directories, but with certain requirements.
- Each package in Python is a directory which **MUST** contain a special file called `__init__.py`.
- This file, which can be empty, indicates that the directory it's in is a Python package.
- That way it can be imported the same way as a module.
If we create a directory called `foo`, which marks the package name, we can then create a module inside that package called `bar`. Then we add the `__init__.py` file inside the `foo` directory. To use the module `bar`, we can import it in two ways:
```python
import foo.bar
```
or:
```python
from foo import bar
```
In the first example above, we have to use the `foo` prefix whenever we access the module `bar`. In the second example, we don't, because we've imported the module to our module's namespace. The `__init__.py` file can also decide which modules the package exports as the API, while keeping other modules internal, by overriding the `__all__` variable like so:
```python
__init__.py:
__all__ = ["bar"]
```
## 12. Input and Output
**URL:** https://www.learnpython.org/en/Input_and_Output
Taking input and showing output in the required way plays an important role in interactive coding. So let's focus on input and output of various data types.
#### input
Use `input()` to read a line of text from stdin. It always returns a string, so convert it to the data type you need with `int()`, `float()`, or `str()`.
```python
# Prints out the input received from stdin
astring = input()          # give hello as input
print(astring)
```
After taking the input we can convert it to our required data type using functions like `int()`, `float()`, `str()`:
```python
num = int(input())
print(num)
decimalnum = float(input())
print(decimalnum)
```
#### How to take two or more data types as input from a single line separated by spaces?
Here we make use of `split()` and `map()` functions:
```python
# give two integers in the first line, and more than two integers in the third line
a, b = map(int, input().split())
array = input().split()
total = 0
for each in array:
    total = total + int(each)
print(a, b, total)  # prints the first two integers from the first line and the sum of the integers of the second line
```
#### Output formatting
You might have already noticed that the `print` function automatically inserts a new line. The use of a comma like in the above code prints the values on a single line separated by a space.
- The `sys` module provides various functions for output formatting, but here we learn how to use basic knowledge of formatting to output in our required way.
- Let's see a few examples to learn output formatting:
```python
a = 5
b = 0.63
c = "hello"
print(f"a is : {a}, b is {b:.4f}, c is {c}")
```
The output must be self explanatory.
## 13. Generators
**URL:** https://www.learnpython.org/en/Generators
Generators create iterators with a different approach: they are functions that return items one at a time using `yield`. When iteration starts, the generator runs until it hits `yield`, then pauses and returns a value. It can produce as many values as needed, even infinitely.
- When an iteration over a set of item starts using the for statement, the generator is run.
- Once the generator's function code reaches a "yield" statement, the generator yields its execution back to the for loop, returning a new value from the set.
- The generator function can generate as many values (possibly infinite) as it wants, yielding each one in its turn.
Here is a simple example of a generator function which returns 7 random integers:
```python
  import random
  def lottery():
      # returns 6 numbers between 1 and 40
      for i in range(6):
          yield random.randint(1, 40)
      # returns a 7th number between 1 and 15
      yield random.randint(1, 15)
  for random_number in lottery():
         print("And the next number is... %d!" %(random_number))
```
This function decides how to generate the random numbers on its own, and executes the yield statements one at a time, pausing in between to yield execution back to the main for loop.
## 14. List Comprehensions
**URL:** https://www.learnpython.org/en/List_Comprehensions
List Comprehensions is a very powerful tool, which creates a new list based on another list, in a single, readable line. For example, let's say we need to create a list of integers which specify the length of each word in a certain sentence, but only if the word is not the word "the".
```python
sentence = "the quick brown fox jumps over the lazy dog"
words = sentence.split()
word_lengths = []
for word in words:
      if word != "the":
          word_lengths.append(len(word))
print(words)
print(word_lengths)
```
Using a list comprehension, we could simplify this process to this notation:
```python
sentence = "the quick brown fox jumps over the lazy dog"
words = sentence.split()
word_lengths = [len(word) for word in words if word != "the"]
print(words)
print(word_lengths)
```
## 15. Lambda functions
**URL:** https://www.learnpython.org/en/Lambda_functions
Normally we define a function using the def keyword somewhere in the code and call it whenever we need to use it.
```python
def sum(a,b):
    return a + b
a = 1
b = 2
c = sum(a,b)
print(c)
```
- Now instead of defining the function somewhere and calling it, we can use python's lambda functions, which are inline functions defined at the same place we use it.
- So we don't need to declare a function somewhere and revisit the code just for a single time use.
They don't need to have a name, so they also called anonymous functions. We define a lambda function using the keyword lambda.
```python
your_function_name = lambda inputs : output
```
So the above sum example using lambda function would be,
```python
a = 1
b = 2
add = lambda x,y : x + y
c = add(a,b)
print(c)
```
Here we are assigning the lambda function to the variable **add**, and upon giving the arguments i.e. a and b, it works like a normal function.
## 16. Multiple Function Arguments
**URL:** https://www.learnpython.org/en/Multiple_Function_Arguments
Every function in Python receives a predefined number of arguments, if declared normally, like this:
```python
def myfunction(first, second, third):
    # do something with the 3 variables
    ...
```
It is possible to declare functions which receive a variable number of arguments, using the following syntax:
```python
def foo(first, second, third, *therest):
    print(f"First: {first}")
    print(f"Second: {second}")
    print(f"Third: {third}")
    print(f"And all the rest... {list(therest)}")
```
The "therest" variable is a list of variables, which receives all arguments which were given to the "foo" function after the first 3 arguments. So calling `foo(1, 2, 3, 4, 5)` will print out:
```python
def foo(first, second, third, *therest):
    print(f"First: {first}")
    print(f"Second: {second}")
    print(f"Third: {third}")
    print(f"And all the rest... {list(therest)}")
foo(1, 2, 3, 4, 5)
```
It is also possible to send functions arguments by keyword, so that the order of the argument does not matter, using the following syntax. The following code yields the following output: `The sum is: 6 Result: 1`
```python
def bar(first, second, third, **options):
    if options.get("action") == "sum":
        print(f"The sum is: {first + second + third}")
    if options.get("number") == "first":
        return first
result = bar(1, 2, 3, action = "sum", number = "first")
print(f"Result: {result}")
```
- The "bar" function receives 3 arguments.
- If an additional "action" argument is received, and it instructs on summing up the numbers, then the sum is printed out.
- Alternatively, the function also knows it must return the first argument, if the value of the "number" parameter, passed into the function, is equal to "first".
## 17. Regular Expressions
**URL:** https://www.learnpython.org/en/Regular_Expressions
Regular Expressions (regex, or `re`) match patterns in text. Python's `re` module handles them. Regex can be complex — consider alternatives first, and use regex as a last resort.

Example: `r"^(From|To|Cc).*@.*"` matches lines starting with From/To/Cc and containing an `@`. Breakdown:
- `^` — start of line
- `(From|To|Cc)` — OR group: match one of these words
- `.*?` — un-greedy match of any characters (except newline)
- `.` — any non-newline character
- `*` — repeat 0 or more times
- `?` — makes `*` un-greedy (match as few as possible)

Matches: `From: user@example.com`, `To: user@example.com`, `Cc: user@example.com`. Full `re` syntax reference: Python docs.
## 18. Exception Handling
**URL:** https://www.learnpython.org/en/Exception_Handling
```mermaid
%%{init: {'flowchart': {'nodeSpacing': 15, 'rankSpacing': 25, 'padding': 8}}}%%
flowchart LR
    Try["try block"] -->|"Error"| Except["except handler"] --> Finally["finally (always)"]
    Try -->|"No Error"| Else["else block"] --> Finally
```
Errors happen — bad input, unavailable resources, memory exhaustion, or programmer mistakes. Python handles these with exceptions. You may have seen one before:

```python
print(a)
#error
Traceback (most recent call last):
  File "<stdin>", line 1, in <module>
NameError: name 'a' is not defined
```

Sometimes you don't want exceptions to stop your program. Use `try/except` to handle them:

```python
def do_stuff_with_number(n):
    print(n)
def catch_this():
    the_list = (1, 2, 3, 4, 5)
    for i in range(20):
        try:
            do_stuff_with_number(the_list[i])
        except IndexError: # Raised when accessing a non-existing index of a list
            do_stuff_with_number(0)
catch_this()
```
There, that wasn't too hard! You can do that with any exception. For more details on handling exceptions, look no further than the Python Docs
## 19. Sets
**URL:** https://www.learnpython.org/en/Sets
Sets store unique items (no duplicates). They support set math: differences, intersections, and unions. For example, to collect unique words from a paragraph:

```python
print(set("my name is Eric and Eric is my name".split()))
```

This prints unique words: "my", "name", "is", "Eric", "and". Duplicates are automatically removed.

For set operations with participants in events A and B:
```python
a = set(["Jake", "John", "Eric"])
print(a)
b = set(["John", "Jill"])
print(b)
```
To find out which members attended both events, you may use the "intersection" method:
```python
a = set(["Jake", "John", "Eric"])
b = set(["John", "Jill"])
print(a.intersection(b))
print(b.intersection(a))
```
To find out which members attended only one of the events, use the "symmetric_difference" method:
```python
a = set(["Jake", "John", "Eric"])
b = set(["John", "Jill"])
print(a.symmetric_difference(b))
print(b.symmetric_difference(a))
```
To find out which members attended only one event and not the other, use the "difference" method:
```python
a = set(["Jake", "John", "Eric"])
b = set(["John", "Jill"])
print(a.difference(b))
print(b.difference(a))
```
To receive a list of all participants, use the "union" method:
```python
a = set(["Jake", "John", "Eric"])
b = set(["John", "Jill"])
print(a.union(b))
```
In the exercise below, use the given lists to print out a set containing all the participants from event A which did not attend event B.
## 20. Serialization
**URL:** https://www.learnpython.org/en/Serialization
Python provides built-in JSON libraries to encode and decode JSON. The `json` module has been part of the standard library since Python 2.6/3.0. In order to use the json module, it must first be imported:
```python
import json
```
- There are two basic formats for JSON data.
- Either in a string or the object datastructure.
- The object datastructure, in Python, consists of lists and dictionaries nested inside each other.
- The object datastructure allows one to use python methods (for lists and dictionaries) to add, list, search and remove elements from the datastructure.
- The String format is mainly used to pass the data into another program or load into a datastructure.
To load JSON back to a data structure, use the "loads" method.  This method takes a string and turns it back into the json object datastructure:
```python
import json
print(json.loads(json_string))
```
To encode a data structure to JSON, use the "dumps" method.  This method takes an object and returns a String:
```python
import json
json_string = json.dumps([1, 2, 3, "a", "b", "c"])
print(json_string)
```
Python supports a Python proprietary data serialization method called `pickle`. You can use it exactly the same way.
```python
import pickle
pickled_string = pickle.dumps([1, 2, 3, "a", "b", "c"])
print(pickle.loads(pickled_string))
```
The aim of this exercise is to print out the JSON string with key-value pair "Me" : 800 added to it.
## 21. Partial functions
**URL:** https://www.learnpython.org/en/Partial_functions
You can create partial functions in python by using the partial function from the functools library. Partial functions allow one to derive a function with x parameters to a function with fewer parameters and fixed values set for the more limited function. Import required:
```python
from functools import partial
```
This code will return 8.
```python
from functools import partial
def multiply(x, y):
        return x * y
# create a new function that multiplies by 2
dbl = partial(multiply, 2)
print(dbl(4))
```
An important note:  the default values will start replacing variables from the left.  The 2 will replace x. y will equal 4 when dbl(4) is called.  It does not make a difference in this example, but it does in the example below.
## 22. Code Introspection
**URL:** https://www.learnpython.org/en/Code_Introspection
Code introspection is the ability to examine classes, functions and keywords to know what they are, what they do and what they know. Python provides several functions and utilities for code introspection.
```python
help()
dir()
hasattr()
id()
type()
repr()
callable()
issubclass()
isinstance()
__doc__
__name__
```
Often the most important one is the help function, since you can use it to find what other functions do.
## 23. Closures
**URL:** https://www.learnpython.org/en/Closures
A Closure is a function object that remembers values in enclosing scopes even if they are not present in memory. Let us get to it step by step
- Firstly, a **Nested Function** is a function defined inside another function.
- It's very important to note that the nested functions can access the variables of the enclosing scope.
- However, at least in python, they are only readonly.
- However, one can use the "nonlocal" keyword explicitly with these variables in order to modify them.
For example:
```python
def transmit_to_space(message):
    "This is the enclosing function"
    def data_transmitter():
        "The nested function"
        print(message)
    data_transmitter()
print(transmit_to_space("Test message"))
```
This works well as the 'data_transmitter' function can access the 'message'. To demonstrate the use of the "nonlocal" keyword, consider this
```python
def print_msg(number):
    def printer():
        "Here we are using the nonlocal keyword"
        nonlocal number
        number=3
        print(number)
    printer()
    print(number)
print_msg(9)
```
Without the nonlocal keyword, the output would be "3 9", however, with its usage, we get "3 3", that is the value of the "number" variable gets modified. Now, how about we return the function object rather than calling the nested function within. (Remember that even functions are objects. (It's Python.))
```python
def transmit_to_space(message):
    "This is the enclosing function"
    def data_transmitter():
        "The nested function"
        print(message)
    return data_transmitter
```
And we call the function as follows:
```python
  def transmit_to_space(message):
    "This is the enclosing function"
    def data_transmitter():
        "The nested function"
        print(message)
    return data_transmitter
  fun2 = transmit_to_space("Burn the Sun!")
  fun2()
```
- Even though the execution of the "transmit_to_space()" was completed, the message was rather preserved.
- This technique by which the data is attached to some code even after end of those other original functions is called as closures in python
ADVANTAGE : Closures can avoid use of global variables and provides some form of data hiding.(Eg. When there are few methods in a class, use closures instead). Also, Decorators in Python make extensive use of closures.
## 24. Decorators
**URL:** https://www.learnpython.org/en/Decorators
```mermaid
%%{init: {'flowchart': {'nodeSpacing': 15, 'rankSpacing': 25, 'padding': 8}}}%%
flowchart LR
    Call["func(x)"] --> Wrap["wrapper(*args, **kwargs)"] --> Pre["Pre-logic"] --> Orig["Original func"] --> Post["Post-logic"]
```
Decorators modify callable objects (functions, methods, classes) by wrapping them. This tutorial covers functions. The syntax:
```python
@decorator
def functions(arg):
    return "value"
```
Is equivalent to:
```python
def function(arg):
    return "value"
function = decorator(function) # this passes the function to the decorator, and reassigns it to the functions
```
As you may have seen, a decorator is just another function which takes a functions and returns one. For example you could do this:
```python
def repeater(old_function):
    def new_function(*args, **kwds): # See learnpython.org/en/Multiple Function Arguments for how *args and **kwds works
        old_function(*args, **kwds) # we run the old function
        old_function(*args, **kwds) # we do it twice
    return new_function # we have to return the new_function, or it wouldn't reassign it to the value
```
This would make a function repeat twice.
```python
>>> @repeater
def multiply(num1, num2):
    print(num1 * num2)
>>> multiply(2, 3)
6
6
```
You can also make it change the output
```python
def double_out(old_function):
    def new_function(*args, **kwds):
        return 2 * old_function(*args, **kwds) # modify the return value
    return new_function
```
change input
```python
def double_Ii(old_function):
    def new_function(arg): # only works if the old function has one argument
        return old_function(arg * 2) # modify the argument passed
    return new_function
```
and do checking.
```python
def check(old_function):
    def new_function(arg):
        if arg < 0: raise (ValueError, "Negative Argument") # This causes an error, which is better than it doing the wrong thing
        old_function(arg)
    return new_function
```
Let's say you want to multiply the output by a variable amount. You could define the decorator and use it as follows:
```python
def multiply(multiplier):
    def multiply_generator(old_function):
        def new_function(*args, **kwds):
            return multiplier * old_function(*args, **kwds)
        return new_function
    return multiply_generator # it returns the new generator
# Usage
@multiply(3) # multiply is not a generator, but multiply(3) is
def return_num(num):
    return num
# Now return_num is decorated and reassigned into itself
return_num(5) # should return 15
```
Decorators can completely ignore the original function or manipulate its doc string and arguments. See http://wiki.python.org/moin/PythonDecoratorLibrary for advanced examples.
## 25. Map Filter Reduce
**URL:** https://www.learnpython.org/en/Map%2C_Filter%2C_Reduce
### Tutorial
`map`, `filter`, and `reduce` apply functions across iterables without manual loops. `map` and `filter` are built-ins; `reduce` is imported from `functools`.

##### Map
`map(func, *iterables)` applies `func` to each element across one or more iterables. The `*` means you can pass as many iterables as `func` has arguments. In Python 3, `map` returns a lazy map object — wrap with `list()` to get a list:

```python
list(map(func, *iterables))
```

The number of arguments to `func` must match the number of iterables passed.
```python
my_pets = ['alfred', 'tabitha', 'william', 'arla']
uppered_pets = []
for pet in my_pets:
    pet_ = pet.upper()
    uppered_pets.append(pet_)
print(uppered_pets)
```
Which would then output `['ALFRED', 'TABITHA', 'WILLIAM', 'ARLA']` With `map()`:

```python
# Python 3
my_pets = ['alfred', 'tabitha', 'william', 'arla']
uppered_pets = list(map(str.upper, my_pets))
print(uppered_pets)
```

Same result. Here `func` is `str.upper` (one argument) and `iterables` is `my_pets` (one iterable). `map` calls `str.upper` on each element automatically — you don't call `str.upper()` yourself.

If `func` needs N arguments, pass N iterables. Example with `round()` (takes 2 args):

```python
# Python 3
circle_areas = [3.56773, 5.57668, 4.00914, 56.24241, 9.01344, 32.00013]
result = list(map(round, circle_areas, range(1, 7)))
print(result)
```

`map` pairs elements positionally and stops when the shortest iterable is exhausted. So `map(round, circle_areas, range(1,3))` returns `[3.6, 5.58]`.

You can also build a custom `zip()` with `map()`:

```python
# Python 3
my_strings = ['a', 'b', 'c', 'd', 'e']
my_numbers = [1, 2, 3, 4, 5]
results = list(map(lambda x, y: (x, y), my_strings, my_numbers))
print(results)
```

Same result as `zip()` — no `def` needed, just a `lambda`.
##### Filter
`filter(func, iterable)` passes each element through `func` and keeps only those that return `True`. `func` must return a boolean and take one argument:

```python
# Python 3
scores = [66, 90, 68, 59, 76, 60, 88, 74, 81, 65]
def is_A_student(score):
    return score > 75
over_75 = list(filter(is_A_student, scores))
print(over_75)
```
- The next example will be a palindrome detector.
- A "palindrome" is a word, phrase, or sequence that reads the same backwards as forwards.
- Let's filter out words that are palindromes from a tuple (`iterable`) of suspected palindromes.
```python
# Python 3
dromes = ("demigod", "rewire", "madam", "freer", "anutforajaroftuna", "kiosk")
palindromes = list(filter(lambda word: word == word[::-1], dromes))
print(palindromes)
```
Which should output `['madam', 'anutforajaroftuna']`. Pretty neat huh? Finally, `reduce()`
##### Reduce
- The next example will be a palindrome detector.
- A "palindrome" is a word, phrase, or sequence that reads the same backwards as forwards.
- Let's filter out words that are palindromes from a tuple (`iterable`) of suspected palindromes.
```python
# Python 3
dromes = ("demigod", "rewire", "madam", "freer", "anutforajaroftuna", "kiosk")
palindromes = list(filter(lambda word: word == word[::-1], dromes))
print(palindromes)
```
Which should output `['madam', 'anutforajaroftuna']`. Pretty neat huh? Finally, `reduce()`

##### Reduce
`reduce` applies a function **of two arguments** cumulatively to the elements of an iterable, optionally starting with an initial argument. It has the following syntax: `reduce(func, iterable[, initial])`
- Where `func` is the function on which each element in the `iterable` gets cumulatively applied to, and `initial` is the optional value that gets placed before the elements of the iterable in the calculation, and serves as a default when the iterable is empty.
- The following should be noted about `reduce()`:
- 1.
- `func` requires two arguments, the first of which is the first element in `iterable` (if `initial` is not supplied) and the second element in `iterable`.
- If `initial` is supplied, then it becomes the first argument to `func` and the first element in `iterable` becomes the second element.
2. `reduce` "reduces" (I know, forgive me) `iterable` into a single value.
As usual, let's see some examples. Let's create our own version of Python's built-in `sum()` function. The `sum()` function returns the sum of all the items in the iterable passed to it.
```python
# Python 3
from functools import reduce
numbers = [3, 4, 6, 9, 34, 12]
def custom_sum(first, second):
    return first + second
result = reduce(custom_sum, numbers)
print(result)
```
The result is `68`. `reduce` applies `custom_sum` cumulatively: it combines the first two elements, then combines that result with the next element, and so on until the iterable is exhausted.
Let's see what happens when I use the optional `initial` value.
```python
# Python 3
from functools import reduce
numbers = [3, 4, 6, 9, 34, 12]
def custom_sum(first, second):
    return first + second
result = reduce(custom_sum, numbers, 10)
print(result)
```
With `initial=10`, the result is `78`. That's all about Python's Map, Reduce, and Filter.

## 26. Python Casting Type Conversion
**URL:** https://www.w3schools.com/python/python_casting.asp
Casting in Python is done using constructor functions:
- **`int()`** – constructs an integer from an integer literal, float (rounds down), or string (if it represents a whole number)
- **`float()`** – constructs a float from an integer, float, or string
- **`str()`** – constructs a string from many data types (int, float, etc.)

```python
x = int(1)       # x will be 1
y = int(2.8)     # y will be 2
z = int("3")     # z will be 3

a = float(1)     # a will be 1.0
b = float(2.8)   # b will be 2.8
c = float("3")   # c will be 3.0
d = float("4.2") # d will be 4.2

e = str("s1")    # e will be 's1'
f = str(2)       # f will be '2'
g = str(3.0)     # g will be '3.0'
```

## 27. Python File Handling
**URL:** https://www.w3schools.com/python/python_file_handling.asp
Python's built-in `open()` function is used to open files and returns a file object.
- **`open(filename, mode)`** – mode `"r"` read, `"w"` write (overwrites), `"a"` append, `"x"` create
- Use `with` to automatically close the file:

```python
# Read a file
with open("demofile.txt", "r") as f:
    content = f.read()

# Write to a file (overwrites)
with open("demofile.txt", "w") as f:
    f.write("Hello World")

# Append to a file
with open("demofile.txt", "a") as f:
    f.write("\nNow the file has more content!")

# Create a new file (fails if exists)
with open("myfile.txt", "x") as f:
    f.write("New file")
```

To delete a file, use the `os` module:
```python
import os
os.remove("demofile.txt")
```

## 28. Python Dates datetime
**URL:** https://www.w3schools.com/python/python_datetime.asp
Python has a built-in `datetime` module for working with dates and times:
```python
import datetime

x = datetime.datetime.now()
print(x)              # current date and time
print(x.year)         # year
print(x.month)        # month (1-12)
print(x.day)          # day of month
print(x.hour)         # hour
print(x.minute)       # minute
print(x.strftime("%A"))  # weekday name
```

Creating a specific date:
```python
x = datetime.datetime(2020, 5, 17)
print(x.strftime("%B %d, %Y"))  # "May 17, 2020"
```

## 29. Python JSON
**URL:** https://www.w3schools.com/python/python_json.asp
Python has a built-in `json` module for parsing JSON strings and converting Python objects to JSON:
```python
import json

# Parse JSON string into Python dict
person = '{"name": "John", "age": 30, "city": "New York"}'
y = json.loads(person)
print(y["age"])  # 30

# Convert Python dict to JSON string
x = {"name": "John", "age": 30, "city": "New York"}
y = json.dumps(x)
print(y)  # {"name": "John", "age": 30, "city": "New York"}
```

## 30. Python PIP
**URL:** https://www.w3schools.com/python/python_pip.asp
PIP is Python's package manager, used to install and manage libraries/packages not in the standard library:
```bash
pip install package_name       # install a package
pip uninstall package_name     # remove a package
pip show package_name          # show package info
pip list                       # list installed packages
```

Example: `pip install numpy` installs the NumPy library.

## 31. Python Class Inheritance
**URL:** https://www.w3schools.com/python/python_inheritance.asp
Inheritance lets a class (child) derive attributes and methods from another class (parent):
```python
class Person:
    def __init__(self, fname, lname):
        self.firstname = fname
        self.lastname = lname
    def printname(self):
        print(self.firstname, self.lastname)

class Student(Person):
    def __init__(self, fname, lname, year):
        super().__init__(fname, lname)  # call parent init
        self.graduationyear = year
    def welcome(self):
        print("Welcome", self.firstname, self.lastname, "to the class of", self.graduationyear)

s = Student("Mike", "Olsen", 2019)
s.welcome()
```

## 32. Python Iterators
**URL:** https://www.w3schools.com/python/python_iterators.asp
An iterator is an object that contains a countable number of values and can be iterated upon. It implements `__iter__()` and `__next__()`:
```python
mytuple = ("apple", "banana", "cherry")
myit = iter(mytuple)

print(next(myit))  # apple
print(next(myit))  # banana
print(next(myit))  # cherry
```

You can also create your own iterator:
```python
class MyNumbers:
    def __iter__(self):
        self.a = 1
        return self
    def __next__(self):
        x = self.a
        self.a += 1
        return x

myclass = MyNumbers()
myiter = iter(myclass)
print(next(myiter))  # 1
print(next(myiter))  # 2
```

## 33. Python Scope
**URL:** https://www.w3schools.com/python/python_scope.asp
Scope determines which part of the code can access a variable:
- **Local scope** – variable defined inside a function, only accessible inside that function
- **Global scope** – variable defined outside functions, accessible anywhere
- Use `global` keyword to modify a global variable inside a function:

```python
x = 300  # global

def myfunc():
    global x
    x = 200  # modifies the global x

myfunc()
print(x)  # 200
```

## 34. General Catches Tips Hints and Common Findings
### Collections Comparison and Default Values
```mermaid
%%{init: {'flowchart': {'nodeSpacing': 15, 'rankSpacing': 25, 'padding': 8}}}%%
flowchart TD
    Need{"Data Need?"} -->|"Key-Value"| Dict["dict (O(1) lookup)"]
    Need -->|"Unique Items"| Set["set (O(1) in)"]
    Need -->|"Ordered Sequence"| Mut{"Mutable?"}
    Mut -->|"Yes, mixed"| List["list"]
    Mut -->|"Yes, numeric"| Arr["array.array"]
    Mut -->|"No / Hashable"| Tup["tuple"]
```

**Table — Python built-in collection types comparison.**
| Type | Properties | Best For | Common Commands |
|---|---|---|---|
| **`list`** `[1, "a"]` | Mutable, ordered, mixed types, `O(n)` `in` | General-purpose ordered sequences | `append(x)`, `insert(i, x)`, `remove(x)`, `pop([i])`, `clear()`, `index(x)`, `count(x)`, `sort()`, `reverse()`, `copy()` |
| **`tuple`** `(1, "a")` | Immutable, ordered, mixed types, hashable | Fixed records, dict keys, multi-return | `len(t)`, `count(x)`, `index(x)`, indexing/slicing (`t[0]`, `t[1:5]`), concatenation (`t1 + t2`), repetition (`t * n`) |
| **`array.array`** `array("i", [1, 2])` | Mutable, ordered, **single C type**, `O(n)` `in` | Compact numeric sequences | `append(x)`, `insert(i, x)`, `remove(x)`, `pop([i])`, `clear()`, `index(x)`, `count(x)`, `extend(iterable)`, `tobytes()`, `frombytes()` |
| **`set`** `{1, 2}` | Mutable, unordered, unique, hashable, `O(1)` `in` | Deduplication, fast membership, set math | `add(x)`, `update(other)`, `remove(x)`, `discard(x)`, `pop()`, `clear()`, `copy()`, `union(other)`, `intersection(other)`, `difference(other)`, `symmetric_difference(other)` |
| **`dict`** `{"a": 1}` | Mutable, insertion-ordered, unique keys, `O(1)` lookup | Key-value mappings, fast lookups | `keys()`, `values()`, `items()`, `get(key, default=None)`, `pop(key[, default])`, `popitem()`, `clear()`, `update([other])`, `setdefault(key, default=None)`, `copy()`, `fromkeys(iterable, value=None)` |

- **Tip:** `next(iter(x), default)` works on any iterable (`list`, `tuple`, `array`, `set`, generator) to safely grab the first item.
