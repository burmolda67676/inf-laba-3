from statistics import median
from timeit import timeit
from itertools import product

EVENTS = "abc"
ACTIONS = ("Отключить нагрев", "Нагревать воду", "Поддерживать температуру")
NEXT = ((1, 0, 0), (1, 0, 2), (2, 0, 2))


class MooreMachine:
    def __init__(self):
        self.state = 0

    def get_output(self):
        return ACTIONS[self.state]

    def process(self, event):
        column = EVENTS.index(event)
        self.state = NEXT[self.state][column]
        return self.get_output()


class MealyMachine:
    transitions = (
        ((1, 1), (0, 0), (0, 0)),
        ((1, 1), (0, 0), (2, 2)),
        ((2, 2), (0, 0), (2, 2))
    )

    def __init__(self):
        self.state = 0

    def process(self, event):
        column = EVENTS.index(event)
        self.state, action = self.transitions[self.state][column]
        return ACTIONS[action]


def turing(word):
    rules = {
        (0, 'a'): ('1', 1, 1), (0, 'b'): ('0', 1, 0), (0, 'c'): ('0', 1, 0),
        (1, 'a'): ('1', 1, 1), (1, 'b'): ('0', 1, 0), (1, 'c'): ('2', 1, 2),
        (2, 'a'): ('2', 1, 2), (2, 'b'): ('0', 1, 0), (2, 'c'): ('2', 1, 2)
    }
    for q in range(3):
        rules[q, '_'] = ('_', 0, 'H')
    tape = dict(enumerate(word))
    head = 0
    state = 0
    while state != 'H':
        symbol = tape.get(head, '_')
        tape[head], move, state = rules[state, symbol]
        head += move
    return ''.join(tape[i] for i in range(len(word)))


def check():
    for length in range(7):
        for word in product(EVENTS, repeat=length):
            moore, mealy = MooreMachine(), MealyMachine()
            result = turing(word)
            for event, digit in zip(word, result):
                x = moore.process(event)
                y = mealy.process(event)
                assert x == y == ACTIONS[int(digit)]
                assert moore.state == mealy.state == int(digit)
    assert turing('aacb') == '1120'
    print('Проверено 1093 последовательности длиной от 0 до 6.')


def benchmark():
    word = 'aacbacbcab' * 1000

    def run(machine):
        for event in word:
            machine.process(event)

    models = (MooreMachine, MealyMachine)
    times = {model: [] for model in models}
    for i in range(15):
        for model in (models if i % 2 == 0 else models[::-1]):
            machine = model()
            seconds = timeit(lambda: run(machine), number=1)
            times[model].append(seconds * 1000)
    for model in models:
        print(model.__name__, '%.3f мс' % median(times[model]))


if __name__ == '__main__':
    check()
    benchmark()
    print('a - включить, b - выключить, c - температура достигнута')
    word = input('События латиницей (Enter для aacb): ').strip().lower() or 'aacb'
    while any(event not in EVENTS for event in word):
        word = input('Используйте только a, b, c: ').strip().lower() or 'aacb'
    moore, mealy = MooreMachine(), MealyMachine()
    print('Вход | Мур | Мили | Действие Мура | Действие Мили')
    for event in word:
        x = moore.process(event)
        y = mealy.process(event)
        print(event, 'q'+str(moore.state), 'q'+str(mealy.state), x, y, sep=' | ')
    print('Лента машины Тьюринга:', turing(word))
