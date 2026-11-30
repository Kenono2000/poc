# LearnPython.org — All Python Lessons
**Source:** https://www.learnpython.org/ (28 lessons)
**Index:** [Hello, World!](#hello-world) | [Variables and Types](#variables-and-types) | [Lists](#lists) | [Basic Operators](#basic-operators) | [String Formatting](#string-formatting) | [Basic String Operations](#basic-string-operations) | [Conditions](#conditions) | [Loops](#loops) | [Functions](#functions) | [Classes and Objects](#classes-and-objects) | [Dictionaries](#dictionaries) | [Modules and Packages](#modules-and-packages) | [Input and Output](#input-and-output) | [Generators](#generators) | [List Comprehensions](#list-comprehensions) | [Lambda functions](#lambda-functions) | [Multiple Function Arguments](#multiple-function-arguments) | [Regular Expressions](#regular-expressions) | [Exception Handling](#exception-handling) | [Sets](#sets) | [Serialization](#serialization) | [Partial functions](#partial-functions) | [Code Introspection](#code-introspection) | [Closures](#closures) | [Decorators](#decorators) | [Map, Filter, Reduce](#map-filter-reduce) | [Parsing CSV Files](#parsing-csv-files) | [DataCamp](#datacamp)
## Hello, World!
**URL:** https://www.learnpython.org/en/Hello%2C_World%21
Python is a very simple language, and has a very straightforward syntax.
It encourages programmers to program without boilerplate (prepared) code.
The simplest directive in Python is the "print" directive -
it simply prints out a line (and also includes a newline, unlike in C).
There are two major Python versions, Python 2 and Python 3. Python 2 and 3 are quite different.
This tutorial uses Python 3, because it more semantically correct and supports newer features.
For example, one difference between Python 2 and 3 is the `print` statement.
In Python 2, the "print" statement is not a function, and therefore it is
invoked without parentheses. However, in Python 3, it is a function, and must be invoked
with parentheses.
To print a string in Python 3, just write:
```python
print("This line will be printed.")
```
#### Indentation
Python uses indentation for blocks, instead of curly braces. Both tabs and spaces are supported, but the standard
indentation requires standard Python code to use four spaces. For example:
```python
x = 1
if x == 1:
    # indented four spaces
    print("x is 1.")
```
### Exercise
Use the "print" function to print the line "Hello, World!".
## Variables and Types
**URL:** https://www.learnpython.org/en/Variables_and_Types
Python is completely object oriented, and not "statically typed". You do not need to declare variables before using them, or declare their type. Every variable in Python is an object.
This tutorial will go over a few basic types of variables.
#### Numbers
Python supports two types of numbers - integers(whole numbers) and floating point numbers(decimals). (It also supports complex numbers, which will not be explained in this tutorial).
To define an integer, use the following syntax:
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
There are additional variations on defining strings that make it easier to include things such as carriage returns, backslashes and Unicode characters. These are beyond the scope of this tutorial, but are covered in the Python documentation.
Simple operators can be executed on numbers and strings:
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
### Exercise
The target of this exercise is to create a string, an integer, and a floating point number. The string should be named `mystring` and should contain the word "hello". The floating point number should be named `myfloat` and should contain the number 10.0, and the integer should be named `myint` and should contain the number 20.
## Lists
**URL:** https://www.learnpython.org/en/Lists
Lists are very similar to arrays. They can contain any type of variable, and they can contain as many variables as you wish. Lists can also be iterated over in a very simple manner. Here is an example of how to build a list.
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
### Exercise
In this exercise, you will need to add numbers and strings to the correct lists using the "append" list method. You must add the numbers 1,2, and 3 to the "numbers" list, and the words 'hello' and 'world' to the strings variable.
You will also have to fill in the variable second_name with the second name in the names list, using the brackets operator `[]`. Note that the index is zero-based, so if you want to access the second item in the list, its index will be 1.
## Basic Operators
**URL:** https://www.learnpython.org/en/Basic_Operators
This section explains how to use basic operators in Python.
#### Arithmetic Operators
Just as any other programming languages, the addition, subtraction, multiplication, and division operators can be used with numbers.
```python
number = 1 + 2 * 3 / 4.0
print(number)
```
Try to predict what the answer will be.  Does python follow order of operations?
Another operator available is the modulo (%) operator, which returns the integer remainder of the division. dividend % divisor = remainder.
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
### Exercise
The target of this exercise is to create two lists called `x_list` and `y_list`,
which contain 10 instances of the variables `x` and `y`, respectively.
You are also required to create a list called `big_list`, which contains
the variables `x` and `y`, 10 times each, by concatenating the two lists you have created.
## String Formatting
**URL:** https://www.learnpython.org/en/String_Formatting
Python uses C-style string formatting to create new, formatted strings. The "%" operator is used to format a set of variables enclosed in a "tuple" (a fixed size list), together with a format string, which contains normal text together with "argument specifiers", special symbols like "%s" and "%d".
Let's say you have a variable called "name" with your user name in it, and you would then like to print(out a greeting to that user.)
```python
# This prints out "Hello, John!"
name = "John"
print("Hello, %s!" % name)
```
To use two or more argument specifiers, use a tuple (parentheses):
```python
# This prints out "John is 23 years old."
name = "John"
age = 23
print("%s is %d years old." % (name, age))
```
Any object which is not a string can be formatted using the %s operator as well. The string which returns from the "repr" method of that object is formatted as the string. For example:
```python
# This prints out: A list: [1, 2, 3]
mylist = [1,2,3]
print("A list: %s" % mylist)
```
Here are some basic argument specifiers you should know:
`%s - String (or any object with a string representation, like numbers)`
`%d - Integers`
`%f - Floating point numbers`
`%.f - Floating point numbers with a fixed amount of digits to the right of the dot.`
`%x/%X - Integers in hex representation (lowercase/uppercase)`
### Exercise
You will need to write a format string which prints out the data using the following syntax:
`Hello John Doe. Your current balance is $53.44.`
## Basic String Operations
**URL:** https://www.learnpython.org/en/Basic_String_Operations
Strings are bits of text. They can be defined as anything between quotes:
```python
astring = "Hello world!"
astring2 = 'Hello world!'
```
As you can see, the first thing you learned was printing a simple sentence. This sentence was stored by Python as a string. However, instead of immediately printing strings out, we will explore the various things you can do to them.
You can also use single quotes to assign a string. However, you will face problems if the value to be assigned itself contains single quotes. For example to assign the string in these bracket(single quotes are ' ') you need to use double quotes only like this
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
That prints out 4, because the location of the first occurrence of the letter "o" is 4 characters away from the first character. Notice how there are actually two o's in the phrase - this method only recognizes the first.
But why didn't it print out 5? Isn't "o" the fifth character in the string? To make things more simple, Python (and most other programming languages) start things at 0 instead of 1. So the index of "o" is 4.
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
If you just have one number in the brackets, it will give you the single character at that index. If you leave out the first number but keep the colon, it will give you a slice from the start to the number you left in. If you leave out the second number, it will give you a slice from the first number to the end.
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
Note that both of them produce same output
There is no function like strrev in C to reverse a string. But with the above mentioned type of slice syntax you can easily reverse a string like this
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
This is used to determine whether the string starts with something or ends with something, respectively. The first one will print True, as the string starts with "Hello". The second one will print False, as the string certainly does not end with "asdfasdfasdf".
```python
astring = "Hello world!"
afewwords = astring.split(" ")
```
This splits the string into a bunch of strings grouped together in a list. Since this example splits at a space, the first item in the list will be "Hello", and the second will be "world!".
### Exercise
Try to fix the code to print out the correct information by changing the string.
## Conditions
**URL:** https://www.learnpython.org/en/Conditions
Python uses boolean logic to evaluate conditions. The boolean values True and False are returned when an expression is compared or evaluated. For example:
```python
x = 2
print(x == 2) # prints out True
print(x == 3) # prints out False
print(x < 3) # prints out True
```
Notice that variable assignment is done using a single equals operator "=", whereas comparison between two variables is done using the double equals operator "==". The "not equals" operator is marked as "!=".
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
#### The "in" operator
The "in" operator could be used to check if a specified object exists within an iterable object container, such as a list:
```python
name = "John"
if name in ["John", "Rick"]:
    print("Your name is either John or Rick.")
```
Python uses indentation to define code blocks, instead of brackets. The standard Python indentation is 4 spaces, although tabs and any other space size will work, as long as it is consistent. Notice that code blocks do not need any termination.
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
#### The 'is' operator
Unlike the double equals operator "==", the "is" operator does not match the values of the variables, but the instances themselves. For example:
```python
x = [1,2,3]
y = [1,2,3]
print(x == y) # Prints out True
print(x is y) # Prints out False
```
#### The "not" operator
Using "not" before a boolean expression inverts it:
```python
print(not False) # Prints out True
print((not False) == (False)) # Prints out False
```
### Exercise
Change the variables in the first section, so that each if statement resolves as True.
## Loops
**URL:** https://www.learnpython.org/en/Loops
There are two types of loops in Python, for and while.
#### The "for" loop
For loops iterate over a given sequence. Here is an example:
```python
primes = [2, 3, 5, 7]
for prime in primes:
    print(prime)
```
For loops can iterate over a sequence of numbers using the "range" and "xrange" functions. The difference between range and xrange is that the range function returns a new list with numbers of that specified range, whereas xrange returns an iterator, which is more efficient. (Python 3 uses the range function, which acts like xrange). Note that the range function is zero based.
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
#### "while" loops
While loops repeat as long as a certain boolean condition is met. For example:
```python
# Prints out 0,1,2,3,4
count = 0
while count < 5:
    print(count)
    count += 1  # This is the same as count = count + 1
```
#### "break" and "continue" statements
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
#### Can we use "else" clause for loops?
Unlike languages like C,CPP.. we can use **else** for loops. When the loop condition of "for" or "while" statement fails then code part in "else" is executed. If a **break** statement is executed inside the for loop then the "else" part is skipped.
Note that the "else" part is executed even if there is a **continue** statement.
Here are a few examples:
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
### Exercise
Loop through and print out all even numbers from the numbers list in the same order they are received. Don't print any numbers that come after 237 in the sequence.
## Functions
**URL:** https://www.learnpython.org/en/Functions
#### What are Functions?
Functions are a convenient way to divide your code into useful blocks, allowing us to order our code, make it more readable, reuse it and save some time. Also functions are a key way to define interfaces so programmers can share their code.
#### How do you write functions in Python?
As we have seen on previous tutorials, Python makes use of blocks.
A block is a area of code of written in the format of:
```python
block_head:
    1st block line
    2nd block line
    ...
```
Where a block line is more Python code (even another block), and the block head is of the following format:
block_keyword block_name(argument1,argument2, ...)
Block keywords you already know are "if", "for", and "while".
Functions in python are defined using the block keyword "def", followed with the function's name as the block's name.
For example:
```python
def my_function():
    print("Hello From My Function!")
```
Functions may also receive arguments (variables passed from the caller to the function).
For example:
```python
def my_function_with_args(username, greeting):
    print("Hello, %s , From My Function!, I wish you %s"%(username, greeting))
```
Functions may return a value to the caller, using the keyword- 'return' .
For example:
```python
def sum_two_numbers(a, b):
    return a + b
```
#### How do you call functions in Python?
Simply write the function's name followed by (), placing any required arguments within the brackets.
For example, lets call the functions written above (in the previous example):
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
### Exercise
In this exercise you'll use an existing function, and while adding your own to create a fully functional program.
- Add a function named `list_benefits()` that returns the following list of strings: "More organized code", "More readable code", "Easier code reuse", "Allowing programmers to share and connect code together"
- Add a function named `build_sentence(info)` which receives a single argument containing a string and returns a sentence starting with the given string and ending with the string " is a benefit of functions!"
- Run and see all the functions work together!
## Classes and Objects
**URL:** https://www.learnpython.org/en/Classes_and_Objects
Objects are an encapsulation of variables and functions into a single entity. Objects get their variables and functions from classes. Classes are essentially a template to create your objects.
A very basic class would look something like this:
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
You can create multiple different objects that are of the same class(have the same variables and functions defined).  However, each object contains independent copies of the variables defined in the class.  For instance, if we were to define another object with the "MyClass" class and then change the string in the variable above:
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
#### init()
The `__init__()` function, is a special function that is called when the class is being initiated.
It's used for assigning values in a class.
```python
class NumberHolder:
   def __init__(self, number):
       self.number = number
   def returnNumber(self):
       return self.number
var = NumberHolder(7)
print(var.returnNumber()) #Prints '7'
```
### Exercise
We have a class defined for vehicles. Create two new vehicles called car1 and car2.
Set car1 to be a red convertible worth $60,000.00 with a name of Fer,
and car2 to be a blue van named Jump worth $10,000.00.
## Dictionaries
**URL:** https://www.learnpython.org/en/Dictionaries
A dictionary is a data type similar to arrays, but works with keys and values instead of indexes. Each value stored in a dictionary can be accessed using a key, which is any type of object (a string, a number, a list, etc.) instead of using its index to address it.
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
Dictionaries can be iterated over, just like a list. However, a dictionary, unlike a list, does not keep the order of the values stored in it. To iterate over key value pairs, use the following syntax:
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
### Exercise
Add "Jake" to the phonebook with the phone number 938273443, and remove Jill from the phonebook.
## Modules and Packages
**URL:** https://www.learnpython.org/en/Modules_and_Packages
In programming, a module is a piece of software that has a specific functionality.
For example, when building a ping pong game, one module may be responsible for the game logic, and
another module draws the game on the screen. Each module consists of a different
file, which may be edited separately.
#### Writing modules
Modules in Python are just Python files with a .py extension. The name of the module is the same as the file name.
A Python module can have a set of functions, classes, or variables defined and implemented.
The example above includes two files:
mygame/
- mygame/game.py
- mygame/draw.py
The Python script `game.py` implements the game. It uses the function `draw_game` from the file `draw.py`,
or in other words, the `draw` module that implements the logic for drawing the game on the screen.
Modules are imported from other modules using the `import` command. In this example, the `game.py` script may
look something like this:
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
In this example, the `game` module imports the `draw` module, which enables it to use functions implemented
in that module. The `main` function uses the local function `play_game` to run the game, and then
draws the result of the game using a function implemented in the `draw` module called `draw_game`. To use
the function `draw_game` from the `draw` module, we need to specify in which module the function is
implemented, using the dot operator. To reference the `draw_game` function from the `game` module,
we need to import the `draw` module and then call `draw.draw_game()`.
When the `import draw` directive runs, the Python interpreter looks for a file in the directory in which the script was executed with the module name and a `.py` suffix. In this case it will look for `draw.py`. If it is found, it will be imported. If it's not found, it will continue looking for built-in modules.
You may have noticed that when importing a module, a `.pyc` file is created. This is a compiled Python file.
Python compiles files into Python bytecode so that it won't have to parse the files each time modules are loaded. If a `.pyc` file exists, it gets loaded instead of the `.py` file. This process is transparent to the user.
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
The advantages of this notation is that you don't have to reference the module over and over. However, a namespace cannot have two objects with the same name, so the `import` command may replace an existing object in the namespace.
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
This might be a bit risky as changes in the module may affect the module which imports it, but it is
shorter, and doesn't require you to specify every object you want to import from the module.
#### Custom import name
Modules may be loaded under any name you want. This is useful when importing a module conditionally
to use the same name in the rest of the code.
For example, if you have two `draw` modules with slighty different names, you may do the following:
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
The first time a module is loaded into a running Python script, it is initialized by executing the code in the module once. If another module in your code imports the same module again, it will not be loaded again, so local variables inside the module act as a "singleton," meaning they are initialized only once.
You can then use this to initialize objects.
For example:
```python
# draw.py
def draw_game():
    # when clearing the screen we can use the main screen object initialized in this module
    clear_screen(main_screen)
    ...
def clear_screen(screen):
    ...
class Screen():
    ...
# initialize main_screen as a singleton
main_screen = Screen()
```
#### Extending module load path
There are a couple of ways to tell the Python interpreter where to look for modules, aside from the
default local directory and built-in modules. You can use the environment variable `PYTHONPATH` to specify additional directories to look for modules like this:
```python
PYTHONPATH=/foo python game.py
```
This executes `game.py`, and enables the script to load modules from the `foo` directory, as well
as the local directory.
You may also use the `sys.path.append` function. Execute it *before* running the `import` command:
```python
sys.path.append("/foo")
```
Now the `foo` directory has been added to the list of paths where modules are looked for.
#### Exploring built-in modules
Check out the full list of built-in modules in the Python standard library here.
Two very important functions come in handy when exploring modules in Python - the `dir` and `help` functions.
To import the module `urllib`, which enables us to create read data from URLs, we `import` the module:
```python
# import the library
import urllib
# use it
urllib.urlopen(...)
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
help(urllib.urlopen)
```
#### Writing packages
Packages are namespaces containing multiple packages and modules. They're just directories, but with certain requirements.
Each package in Python is a directory which **MUST** contain a special file called `__init__.py`. This file, which can be empty, indicates that the directory it's in is a Python package. That way it can be imported the same way as a module.
If we create a directory called `foo`, which marks the package name, we can then create a module inside that
package called `bar`. Then we add the `__init__.py` file inside the `foo` directory.
To use the module `bar`, we can import it in two ways:
```python
import foo.bar
```
or:
```python
from foo import bar
```
In the first example above, we have to use the `foo` prefix whenever we access the module `bar`. In the second example, we don't, because we've imported the module to our module's namespace.
The `__init__.py` file can also decide which modules the package exports as the API, while keeping other modules internal, by overriding the `__all__` variable like so:
```python
__init__.py:
__all__ = ["bar"]
```
### Exercise
In this exercise, print an alphabetically sorted list of all the functions in the `re` module containing the word `find`.
## Input and Output
**URL:** https://www.learnpython.org/en/Input_and_Output
Taking input and showing output in the required way plays an important role in interactive coding. So let's focus on input and output of various data types.
#### input()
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
You might have already noticed that the `print` statement automatically inserts a new line. The use of a comma like in the above code prints the values on a single line separated by a space.
The `sys` module provides various functions for output formatting, but here we learn how to use basic knowledge of formatting to output in our required way. Let's see a few examples to learn output formatting:
```python
a = 5
b = 0.63
c = "hello"
print("a is : %d, b is %0.4f, c is %s" % (a, b, c))
```
The output must be self explanatory.
### Exercise
Complete the code below so that it reads three integers from a single line, converts each to an `int`, and prints their sum.
## Generators
**URL:** https://www.learnpython.org/en/Generators
Generators are very easy to implement, but a bit difficult to understand.
Generators are used to create iterators, but with a different approach. Generators are simple functions which return an iterable set of items, one at a time, in a special way.
When an iteration over a set of item starts using the for statement, the generator is run. Once the generator's function code reaches a "yield" statement, the generator yields its execution back to the for loop, returning a new value from the set. The generator function can generate as many values (possibly infinite) as it wants, yielding each one in its turn.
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
### Exercise
Write a generator function which returns the Fibonacci series. They are calculated using the following formula: The first two numbers of the series is always equal to 1, and each consecutive number returned is the sum of the last two numbers.
Hint: Can you use only two variables in the generator function? Remember that assignments can be done simultaneously. The code
```python
a = 1
b = 2
a, b = b, a
print(a, b)
```
will simultaneously switch the values of a and b.
## List Comprehensions
**URL:** https://www.learnpython.org/en/List_Comprehensions
List Comprehensions is a very powerful tool, which creates a new list based on another list, in a single, readable line.
For example, let's say we need to create a list of integers which specify the length of each word in a certain sentence, but only if the word is not the word "the".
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
### Exercise
Using a list comprehension, create a new list called "newlist" out of the list "numbers", which contains only the positive numbers from the list, as integers.
## Lambda functions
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
Now instead of defining the function somewhere and calling it, we can use python's lambda functions, which are inline functions defined at the same place we use it. So we don't need to declare a function somewhere and revisit the code just for a single time use.
They don't need to have a name, so they also called anonymous functions. We define a lambda function using the keyword lambda.
```python
your_function_name = lambda inputs : output
```
So the above sum example using lambda function would be,
```python
a = 1
b = 2
sum = lambda x,y : x + y
c = sum(a,b)
print(c)
```
Here we are assigning the lambda function to the variable **sum**, and upon giving the arguments i.e. a and b, it works like a normal function.
### Exercise
Write a program using lambda functions to check if a number in the given list is odd. Print "True" if the number is odd or "False" if not for each element.
## Multiple Function Arguments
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
    print("First: %s" % first)
    print("Second: %s" % second)
    print("Third: %s" % third)
    print("And all the rest... %s" % list(therest))
```
The "therest" variable is a list of variables, which receives all arguments which were given to the "foo" function after the first 3 arguments. So calling `foo(1, 2, 3, 4, 5)` will print out:
```python
def foo(first, second, third, *therest):
    print("First: %s" %(first))
    print("Second: %s" %(second))
    print("Third: %s" %(third))
    print("And all the rest... %s" %(list(therest)))
foo(1, 2, 3, 4, 5)
```
It is also possible to send functions arguments by keyword, so that the order of the argument does not matter, using the following syntax. The following code yields the following output:
`The sum is: 6
Result: 1`
```python
def bar(first, second, third, **options):
    if options.get("action") == "sum":
        print("The sum is: %d" %(first + second + third))
    if options.get("number") == "first":
        return first
result = bar(1, 2, 3, action = "sum", number = "first")
print("Result: %d" %(result))
```
The "bar" function receives 3 arguments. If an additional "action" argument is received, and it instructs on summing up the numbers, then the sum is printed out. Alternatively, the function also knows it must return the first argument, if the value of the "number" parameter, passed into the function, is equal to "first".
### Exercise
Fill in the `foo` and `bar` functions so they can receive a variable amount of arguments (3 or more)
The `foo` function must return the amount of extra arguments received.
The `bar` must return `True` if the argument with the keyword `magicnumber` is worth 7, and `False` otherwise.
## Regular Expressions
**URL:** https://www.learnpython.org/en/Regular_Expressions
Regular Expressions (sometimes shortened to regexp, regex, or re) are a
tool for matching patterns in text. In Python, we have the re module.
The applications for regular expressions are wide-spread, but they are
fairly complex, so when contemplating using a regex for a certain task,
think about alternatives, and come to regexes as a last resort.
An example regex is `r"^(From|To|Cc).*[email protected]"` Now for an
explanation:
the caret `^` matches text at the beginning of a line. The following
group, the part with `(From|To|Cc)` means that the line has to start with
one of the words that are separated by the pipe `|`. That is called
the OR operator, and the regex will match if the line starts with any
of the words in the group. The `.*?` means to un-greedily match any
number of  characters, except the newline `\n` character. The un-greedy
part means to match as few repetitions as possible. The `.` character
means any non-newline character, the `*` means to repeat 0 or more
times, and the `?` character makes it un-greedy.
So, the following lines would be matched by that regex:
`From: [email protected]`
`To: !asp]A complete reference for the re syntax is available at the python
docs.
As an example of a "proper" email-matching regex (like the one in the
exercise), see this
## Exception Handling
**URL:** https://www.learnpython.org/en/Exception_Handling
When programming, errors happen. It's just a fact of life.
Perhaps the user gave bad input. Maybe a network resource was
unavailable. Maybe the program ran out of memory. Or the programmer
may have even made a mistake!
Python's solution to errors are exceptions. You might have seen an
exception before.
```python
print(a)
#error
Traceback (most recent call last):
  File "<stdin>", line 1, in <module>
NameError: name 'a' is not defined
```
Oops! Forgot to assign a value to the 'a' variable.
But sometimes you don't want exceptions to completely stop the
program. You might want to do something special when an exception
is raised. This is done in a *try/except* block.
Here's a trivial example: Suppose you're iterating over a list. You
need to iterate over 20 numbers, but the list is made from user input,
and might not have 20 numbers in it. After you reach the end of the
list, you just want the rest of the numbers to be interpreted as a 0.
Here's how you could do that:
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
There, that wasn't too hard! You can do that with any exception. For
more details on handling exceptions, look no further than the
Python Docs
### Exercise
Handle all the exception! Think back to the previous lessons to return the last name of the actor.
## Sets
**URL:** https://www.learnpython.org/en/Sets
Sets are lists with no duplicate entries. Let's say you want to collect a list of words used in a paragraph:
```python
print(set("my name is Eric and Eric is my name".split()))
```
This will print out a list containing "my", "name", "is", "Eric", and finally "and". Since the rest of the sentence uses words which are already in the set, they are not inserted twice.
Sets are a powerful tool in Python since they have the ability to calculate differences and intersections between other sets. For example, say you have a list of participants in events A and B:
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
## Serialization
**URL:** https://www.learnpython.org/en/Serialization
Python provides built-in JSON libraries to encode and decode JSON.
In Python 2.5, the simplejson module is used, whereas in Python 2.7, the json module is used. Since this interpreter uses Python 2.7, we'll be using json.
In order to use the json module, it must first be imported:
```python
import json
```
There are two basic formats for JSON data.  Either in a string or the object datastructure.  The object datastructure, in Python, consists of lists and dictionaries nested inside each other.  The object datastructure allows one to use python methods (for lists and dictionaries) to add, list, search and remove elements from the datastructure.  The String format is mainly used to pass the data into another program or load into a datastructure.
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
Python supports a Python proprietary data serialization method called pickle (and a faster alternative called cPickle).
You can use it exactly the same way.
```python
import pickle
pickled_string = pickle.dumps([1, 2, 3, "a", "b", "c"])
print(pickle.loads(pickled_string))
```
The aim of this exercise is to print out the JSON string with key-value pair "Me" : 800 added to it.
## Partial functions
**URL:** https://www.learnpython.org/en/Partial_functions
You can create partial functions in python by using the partial function from the functools library.
Partial functions allow one to derive a function with x parameters to a function with fewer parameters and fixed values set for the more limited function.
Import required:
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
An important note:  the default values will start replacing variables from the left.  The 2 will replace x.
y will equal 4 when dbl(4) is called.  It does not make a difference in this example, but it does in the example below.
### Exercise
Edit the function provided by calling partial() and replacing the first three variables in func(). Then print with the new partial function using only one input variable so that the output equals 60.
## Code Introspection
**URL:** https://www.learnpython.org/en/Code_Introspection
Code introspection is the ability to examine classes, functions and keywords to know what they are, what they do and what they know.
Python provides several functions and utilities for code introspection.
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
### Exercise
Print a list of all attributes of the given Vehicle object.
## Closures
**URL:** https://www.learnpython.org/en/Closures
A Closure is a function object that remembers values in enclosing scopes even if they are not present in memory. Let us get to it step by step
Firstly, a **Nested Function** is a function defined inside another function. It's very important to note that the nested functions can access the variables of the enclosing scope. However, at least in python, they are only readonly. However, one can use the "nonlocal" keyword explicitly with these variables in order to modify them.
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
Without the nonlocal keyword, the output would be "3 9", however, with its usage, we get "3 3", that is the value of the "number" variable gets modified.
Now, how about we return the function object rather than calling the nested function within. (Remember that even functions are objects. (It's Python.))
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
Even though the execution of the "transmit_to_space()" was completed, the message was rather preserved. This technique by which the data is attached to some code even after end of those other original functions is called as closures in python
ADVANTAGE : Closures can avoid use of global variables and provides some form of data hiding.(Eg. When there are few methods in a class, use closures instead).
Also, Decorators in Python make extensive use of closures.
### Exercise
Make a nested loop and a python closure to make functions to get multiple multiplication functions using closures. That is using closures, one could make functions to create multiply_with_5() or multiply_with_4() functions using closures.
## Decorators
**URL:** https://www.learnpython.org/en/Decorators
Decorators allow you to make simple modifications to callable objects like functions, methods, or classes. We shall deal with functions for this tutorial. The syntax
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
    def new_function(*args, **kwds): # See learnpython.org/en/Multiple%20Function%20Arguments for how *args and **kwds works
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
You can do anything you want with the old function, even completely ignore it! Advanced decorators can also manipulate the doc string and argument number.
For some snazzy decorators, go to http://wiki.python.org/moin/PythonDecoratorLibrary.
### Exercise
Make a decorator factory which returns a decorator that decorates functions with one argument. The factory should take one argument, a type, and then returns a decorator that makes function should check if the input is the correct type. If it is wrong, it should print("Bad Type") (In reality, it should raise an error, but error raising isn't in this tutorial). Look at the tutorial code and expected output to see what it is if you are confused (I know I would be.) Using isinstance(object, type_of_object) or type(object) might help.
## Map, Filter, Reduce
**URL:** https://www.learnpython.org/en/Map%2C_Filter%2C_Reduce
### Tutorial
Map, Filter, and Reduce are paradigms of functional programming. They allow the programmer (you) to write simpler, shorter code, without neccessarily needing to bother about intricacies like loops and branching.
Essentially, these three functions allow you to apply a function across a number of iterables, in one fell swoop. `map` and `filter` come built-in with Python (in the `__builtins__` module) and require no importing. `reduce`, however, needs to be imported as it resides in the `functools` module. Let's get a better understanding of how they all work, starting with `map`.
##### Map
The `map()` function in python has the following syntax:
`map(func, *iterables)`
Where `func` is the function on which each element in `iterables` (as many as they are) would be applied on. Notice the asterisk(`*`) on `iterables`? It means there can be as many iterables as possible, in so far `func` has that exact number as required input arguments. Before we move on to an example, it's important that you note the following:
- In Python 2, the `map()` function returns a list. In Python 3, however, the function returns a `map object` which is a generator object. To get the result as a list, the built-in `list()` function can be called on the map object. i.e. `list(map(func, *iterables))`
- The number of arguments to `func` must be the number of `iterables` listed.
Let's see how these rules play out with the following examples.
Say I have a list (`iterable`) of my favourite pet names, all in lower case and I need them in uppercase. Traditonally, in normal pythoning, I would do something like this:
```python
my_pets = ['alfred', 'tabitha', 'william', 'arla']
uppered_pets = []
for pet in my_pets:
    pet_ = pet.upper()
    uppered_pets.append(pet_)
print(uppered_pets)
```
Which would then output `['ALFRED', 'TABITHA', 'WILLIAM', 'ARLA']`
With `map()` functions, it's not only easier, but it's also much more flexible. I simply do this:
```python
# Python 3
my_pets = ['alfred', 'tabitha', 'william', 'arla']
uppered_pets = list(map(str.upper, my_pets))
print(uppered_pets)
```
Which would also output the same result. Note that using the defined `map()` syntax above, `func` in this case is `str.upper` and `iterables` is the `my_pets` list -- just one iterable. Also note that we did not call the `str.upper` function (doing this: `str.upper()`), as the map function does that for us on *each element in the `my_pets` list*.
What's more important to note is that the `str.upper` function requires only **one** argument by definition and so we passed just **one** iterable to it. So, *if the function you're passing requires two, or three, or n arguments*, then *you need to pass in two, three or n iterables to it*. Let me clarify this with another example.
Say I have a list of circle areas that I calculated somewhere, all in five decimal places. And I need to round each element in the list up to its position decimal places, meaning that I have to round up the first element in the list to one decimal place, the second element in the list to two decimal places, the third element in the list to three decimal places, etc. With `map()` this is a piece of cake. Let's see how.
Python already blesses us with the `round()` built-in function that takes two arguments -- the number to round up and the number of decimal places to round the number up to. So, since the function requires **two** arguments, we need to pass in **two** iterables.
```python
# Python 3
circle_areas = [3.56773, 5.57668, 4.00914, 56.24241, 9.01344, 32.00013]
result = list(map(round, circle_areas, range(1, 7)))
print(result)
```
See the beauty of `map()`? Can you imagine the flexibility this evokes?
The `range(1, 7)` function acts as the second argument to the `round` function (the number of required decimal places per iteration). So as `map` iterates through `circle_areas`, during the first iteration, the first element of `circle_areas`, `3.56773` is passed along with the first element of `range(1,7)`, `1` to `round`, making it effectively become `round(3.56773, 1)`. During the second iteration, the second element of `circle_areas`, `5.57668` along with the second element of `range(1,7)`, `2` is passed to `round` making it translate to `round(5.57668, 2)`. This happens until the end of the `circle_areas` list is reached.
I'm sure you're wondering: "What if I pass in an iterable less than or more than the length of the first iterable? That is, what if I pass `range(1, 3)` or `range(1, 9999)` as the second iterable in the above function". And the answer is simple: nothing! Okay, that's not true. "Nothing" happens in the sense that the `map()` function will not raise any exception, it will simply iterate over the elements until it can't find a second argument to the function, at which point it simply stops and returns the result.
So, for example, if you evaluate `result = list(map(round, circle_areas, range(1, 3)))`, you won't get any error even as the length of `circle_areas` and the length of `range(1, 3)` differ. Instead, this is what Python does: It takes the first element of `circle_areas` and the first element of `range(1,3)` and passes it to `round`. `round` evaluates it then saves the result. Then it goes on to the second iteration, second element of `circle_areas` and second element of `range(1,3)`, `round` saves it again. Now, in the third iteration (`circle_areas` has a third element), Python takes the third element of `circle_areas` and then tries to take the third element of `range(1,3)` but since `range(1,3)` does not have a third element, Python simply stops and returns the result, which in this case would simply be `[3.6, 5.58]`.
Go ahead, try it.
```python
# Python 3
circle_areas = [3.56773, 5.57668, 4.00914, 56.24241, 9.01344, 32.00013]
result = list(map(round, circle_areas, range(1, 3)))
print(result)
```
The same thing happens if `circle_areas` is less than the length of the second iterable. Python simply stops when it can't find the next element in one of the iterables.
To consolidate our knowledge of the `map()` function, we are going to use it to implement our own custom `zip()` function. The `zip()` function is a function that takes a number of iterables and then creates a tuple containing each of the elements in the iterables. Like `map()`, in Python 3, it returns a generator object, which can be easily converted to a list by calling the built-in `list` function on it. Use the below interpreter session to get a grip of `zip()` before we create ours with `map()`
```python
# Python 3
my_strings = ['a', 'b', 'c', 'd', 'e']
my_numbers = [1, 2, 3, 4, 5]
results = list(zip(my_strings, my_numbers))
print(results)
```
As a bonus, can you guess what would happen in the above session if `my_strings` and `my_numbers` are not of the same length? No? try it! Change the length of one of them.
Onto our own custom `zip()` function!
```python
# Python 3
my_strings = ['a', 'b', 'c', 'd', 'e']
my_numbers = [1, 2, 3, 4, 5]
results = list(map(lambda x, y: (x, y), my_strings, my_numbers))
print(results)
```
Just look at that! We have the same result as `zip`.
Did you also notice that I didn't even need to create a function using the `def my_function()` standard way? That's how flexible `map()`, and Python in general, is! I simply used a `lambda` function. This is not to say that using the standard function definition method (of `def function_name()`) isn't allowed, it still is. I simply preferred to write less code (be "Pythonic").
That's all about map. Onto `filter()`
##### Filter
While `map()` passes each element in the iterable through a function and returns the result of all elements having passed through the function, `filter()`, first of all, requires the function to return boolean values (true or false) and then passes each element in the iterable through the function, "filtering" away those that are false. It has the following syntax:
`filter(func, iterable)`
The following points are to be noted regarding `filter()`:
- Unlike `map()`, only one iterable is required.
- The `func` argument is required to return a boolean type. If it doesn't, `filter` simply returns the `iterable` passed to it. Also, as only one iterable is required, it's implicit that `func` must only take one argument.
- `filter` passes each element in the iterable through `func` and returns **only** the ones that evaluate to true. I mean, it's right there in the name --  a "filter".
Let's see some examples
The following is a list (`iterable`) of the scores of 10 students in a Chemistry exam. Let's filter out those who passed with scores more than 75...using `filter`.
```python
# Python 3
scores = [66, 90, 68, 59, 76, 60, 88, 74, 81, 65]
def is_A_student(score):
    return score > 75
over_75 = list(filter(is_A_student, scores))
print(over_75)
```
The next example will be a palindrome detector. A "palindrome" is a word, phrase, or sequence that reads the same backwards as forwards. Let's filter out words that are palindromes from a tuple (`iterable`) of suspected palindromes.
```python
# Python 3
dromes = ("demigod", "rewire", "madam", "freer", "anutforajaroftuna", "kiosk")
palindromes = list(filter(lambda word: word == word[::-1], dromes))
print(palindromes)
```
Which should output `['madam', 'anutforajaroftuna']`.
Pretty neat huh? Finally, `reduce()`
##### Reduce
`reduce` applies a function **of two arguments** cumulatively to the elements of an iterable, optionally starting with an initial argument. It has the following syntax:
`reduce(func, iterable[, initial])`
Where `func` is the function on which each element in the `iterable` gets cumulatively applied to, and `initial` is the optional value that gets placed before the elements of the iterable in the calculation, and serves as a default when the iterable is empty. The following should be noted about `reduce()`:
1. `func` requires two arguments, the first of which is the first element in `iterable` (if `initial` is not supplied) and the second element in `iterable`. If `initial` is supplied, then it becomes the first argument to `func` and the first element in `iterable` becomes the second element.
2. `reduce` "reduces" (I know, forgive me) `iterable` into a single value.
As usual, let's see some examples.
Let's create our own version of Python's built-in `sum()` function. The `sum()` function returns the sum of all the items in the iterable passed to it.
```python
# Python 3
from functools import reduce
numbers = [3, 4, 6, 9, 34, 12]
def custom_sum(first, second):
    return first + second
result = reduce(custom_sum, numbers)
print(result)
```
The result, as you'll expect is `68`.
So, what happened?
As usual, it's all about iterations: `reduce` takes the first and second elements in `numbers` and passes them to `custom_sum` respectively. `custom_sum` computes their sum and returns it to `reduce`. `reduce` then takes that result and applies it as the first element to `custom_sum` and takes the next element (third) in `numbers` as the second element to `custom_sum`. It does this continuously (cumulatively) until `numbers` is exhausted.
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
The result, as you'll expect, is `78` because `reduce`, initially, uses `10` as the first argument to `custom_sum`.
That's all about Python's Map, Reduce, and Filter. Try on the below exercises to help ascertain your understanding of each function.
### Exercise
In this exercise, you'll use each of `map`, `filter`, and `reduce` to fix broken code.
## Parsing CSV Files
**URL:** https://www.learnpython.org/en/Parsing_CSV_Files
#### What is CSV?
CSV stands for 'Comma Separated Values'. CSV format is the most common import and export format for databases and spreadsheets. A CSV file is a simple text file that contains a list of data. They mostly use the comma(,) character to delimit data, but sometimes use other characters i.e semicolons or tabs.
Sample CSV data:
...
column 1 name,column 2 name, column 3 name
first row data 1,first row data 2,first row data 3
second row data 1,second row data 2,second row data 3
...
#### CSV module in Python
While Python have the built-in open() function to work with CSV files or any other plain text file, there is a dedicated csv module which implements classes to read and write data in csv format that makes working with CSV files much easier.
#### CSV module important functions
```python
csv.field_size_limit – return maximum field size
csv.get_dialect – get the dialect which is associated with the name
csv.list_dialects – show all registered dialects
csv.reader – read data from a csv file
csv.register_dialect - associate dialect with name
csv.writer – write data to a csv file
csv.unregister_dialect - delete the dialect associated with the name the dialect registry
csv.QUOTE_ALL - Quote everything, regardless of type.
csv.QUOTE_MINIMAL - Quote fields with special characters
csv.QUOTE_NONNUMERIC - Quote all fields that aren't numbers value
csv.QUOTE_NONE – Don't quote anything in output
```
#### How do you use csv module?
first import csv module in your python program.
```python
import csv
```
writer and reader functions allow you to edit, modify, and transform the data in a CSV file.
How to Read a CSV File :-
To read data from CSV files we use reader function to generate a reader object.
For example:
```python
with open(filename, 'r') as csvfile:
    csvreader = csv.reader(csvfile)
```
Here, we first open the CSV file in READ mode and name the file onject as csvfile. We use context manager to open file so that we don't have to worry about closing file. csv.reader function takes file object as input and returns an iterable object. We save the iterable object as csvreader.
As we know, csvreader is an iterable object and therefore we can iterate using for loop:
example 1:
```python
with open(filename, 'r') as csvfile:
    csvreader = csv.reader(csvfile)
    for row in csvreader:
        print(row)
```
Above code will print all the rows we read from csv file. Please note that we open file with 'r' mode when it already exists.
What's next?
cvreader is an iterable object. Hence, .next() method returns the current row and advances the iterator to the next row.
f
example 2:
```python
with open(filename, 'r') as csvfile:
    csvreader = csv.reader(csvfile)
    fields = csvreader.next()
    for row in csvreader:
        print(row)
```
In example 1, you would see all rows printed on console along with header. In example 2, .next() method reads header in fields object and advances the iterator to next row and therefore all rows are printed except the header.
How to write in a CSV File-
To write in a csv file, csv module provides csv.writer function. To write data, we first open the CSV file in WRITE mode('w'). The file object is named as csvfile. We save the csv.writer object as csvwriter.
Example:
#declare header
fields = ['column1','column2', 'column3']
```python
#declare rows
rows = [["foo", "bar", "spam"],
       ["oof", "rab", "maps"],
       ["writerow", "isn't", "writerows"]]
filename = "university_records.csv"
with open(filename, 'w') as csvfile:
    csvwriter = csv.writer(csvfile)
    csvwriter.writerow(fields)
    csvwriter.writerows(rows)
```
In above example, writerow() function will write a single row which is fields object whereas writerows() method will write entire list of rows defined above into csv file.
Now let us go a step ahead. Read content of one csv file and write into another csv file.
Example:
```python
with open('newfilename.csv', 'w') as f2:
    with open('mycsvfile.csv', mode='r') as f1:
        reader = csv.reader(f1)
        csvwriter = csv.writer(f2)
        header = next(reader)  # store the headers and advance reader pointer
        csvwriter.writerow(header) #writes the header into new file
        for row in reader:
            csvwriter.writerow(row)
```
Here, we are opening 'newfilename.csv' in 'W' mode as f2 and opening 'mycsvfile.csv' in 'r' mode as f1. We are making use of .next(), .reader(),.writer(), .writerow() functions of csv module. Using .next(), we are advancing the reader pointer and using csvwriter.writerow() we are writing incoming row one at a time.
#### DictReader and DictWriter classes in Python
below are two important classes in python to read and write csv files.
csv.Dictwriter class
csv.DictReader class
The DictReader and DictWriter are classes available in Python for reading and writing to CSV. Although they are similar to the reader and writer functions, these classes use dictionary objects to read and write to csv files.
DictReader:
It creates an object which maps the information read into a dictionary whose keys are given by the fieldnames parameter. This parameter is optional, but when not specified in the file, the first row data becomes the keys of the dictionary.
Example csv(info.csv)
.....
firstname, lastname
foo, bar
foo1, bar1
.....
Example:
```python
    import csv
    with open('info.csv') as csvfile:
    reader = csv.DictReader(csvfile)
    for row in reader:
        print(row['firstname'], row['lastname'])
```
DictWriter:
The csv.DictWriter class operates like a regular writer but maps Python dictionaries into CSV rows. The fieldnames parameter is a sequence of keys that identify the order in which values in the dictionary passed to the writerow() method are written to the CSV file. The class is defined as csv.DictWriter(csvfile, fieldnames, restval='', extrasaction='raise', dialect='excel', *args, **kwds)
Example:
```python
    import csv
    f = open('info.csv', 'w')
    with f:
        fnames = ['firstname', 'lastname']
        writer = csv.DictWriter(f, fieldnames=fnames)
        writer.writeheader()
        writer.writerow({'firstname' : 'Rob', 'last_name': 'Scott'})
        writer.writerow({'firstname' : 'Tom', 'last_name': 'Brown'})
        writer.writerow({'firstname' : 'Henry', 'last_name': 'Smith'})
```
### Exercise
In this exercise, you will be working with CSV data. Your task is to create a Python program that reads data from a CSV file and writes it to another CSV file, ensuring that only rows where the value in the first column is greater than 50 are included in the output file.
## DataCamp
**URL:** https://www.learnpython.org/en/DataCamp
This section does not exist yet.
To contribute tutorials, simply fork the following repository:
https://github.com/ronreiter/interactive-tutorials
Then you may add or edit tutorials, and then send me a pull request.
To write a tutorial, simply create a Markdown page under the relevant directory in the `tutorials` directory, and link it in the welcome screen in the relevant section. After adding it, please make sure that it linked correctly by running the Flask web server.
To link to the tutorial that you have created, create a link from the page you would like to link from (usually the `Welcome.md` page) using double brackets.
Each tutorial consists of a brief explanation of the subject, and a short exercise which will test the user. Once the user has finished modifying the code according to the exercise, it should execute to print out the expected output that you will provide.
Every tutorial must have the following structure:
#### File name.md
```python
Tutorial
--------
Here you may write text that explains a certain feature.
Exercise
--------
Here you will need to write the purpose of the exercise. Finishing the exercise correctly
must be accomplished using the new feature that you are explaining.
Tutorial Code
-------------
Write a code block that will appear on the interpreter window. For example, you may
write an empty function, which the user must complete in order to finish the exercise.
Expected Output
---------------
Write a code block that will describe the exact output expected from the modified code,
if it has been modified correctly.
Solution
--------
Write the solution code to the problem.
```
