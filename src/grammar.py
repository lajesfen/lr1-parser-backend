class Grammar:
    def __init__(self):
        self.terminals = set()
        self.non_terminals = set()
        self.first_sets = {}
        self.productions = {}
        self.start_symbol = ""

    def load(self, string: str):
        lines = [line.strip() for line in string.splitlines() if line.strip()]

        first_head = None
        for line in lines:
            if not line or "->" not in line:
                continue

            head, body = line.split("->", 1)
            head = head.strip()
            self.non_terminals.add(head)

            if first_head is None:
                first_head = head
            
            if head not in self.productions:
                self.productions[head] = []
            
            productions_str = body.split('|')
            for prod_str in productions_str:
                symbols = prod_str.strip().split()

                if not symbols or symbols == ["''"]:
                    self.productions[head].append([])
                else:
                    self.productions[head].append(symbols)
            
        if first_head is None:
            print("ERR: Las gramaticas no son validas.")
            return False
        
        all_symbols = set(sym for prods in self.productions.values() for prod in prods for sym in prod)
        self.terminals = all_symbols - self.non_terminals
        self.terminals.add('$')

        # Add additional non-terminal for S'
        self.start_symbol = first_head + "'"
        self.non_terminals.add(self.start_symbol)

        self.productions[self.start_symbol] = [[first_head]]

        return True
    
    def compute_first_table(self):
        for terminal in self.terminals:
            self.first_sets[terminal] = {terminal}
        
        for non_terminal in self.non_terminals:
            self.first_sets[non_terminal] = set()

        changed = True
        while changed:
            changed = False

            for head, bodies in self.productions.items():
                for body in bodies:
                    can_produce_epsilon = True
                    for symbol in body:
                        first_of_symbol = self.first_sets[symbol]
                        initial_size = len(self.first_sets[head])

                        self.first_sets[head].update(first_of_symbol - {'ε'})

                        if len(self.first_sets[head]) > initial_size:
                            changed = True

                        if 'ε' not in first_of_symbol:
                            can_produce_epsilon = False
                            break
                    
                    if can_produce_epsilon:
                        if 'ε' not in self.first_sets[head]:
                            self.first_sets[head].add('ε')
                            changed = True
        
        return self.first_sets
    
    def first_sequence(self, sequence: tuple):
        result = set()
        can_epsilon = True

        for symbol in sequence:
            first_sym = self.first_sets[symbol]
            result.update(first_sym - {'ε'})
            if 'ε' not in first_sym:
                can_epsilon = False
                break

        if can_epsilon:
            result.add('ε')
        return result
    
    def to_json(self):
        return {
            "start_symbol": self.start_symbol,
            "non_terminals": sorted(list(self.non_terminals)),
            "terminals": sorted(list(self.terminals)),
            "productions": {
                head: [" ".join(body) for body in bodies]
                for head, bodies in self.productions.items()
            },
            "first": {symbol: sorted(list(first_set)) for symbol, first_set in self.first_sets.items()},
        }