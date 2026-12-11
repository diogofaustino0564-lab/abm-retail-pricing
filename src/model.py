import mesa
from .agents import ConsumerAgent


class RetailModel(mesa.Model):
    def __init__(
        self,
        n_agents=500,
        promo_frequency=30,
        promo_duration=3,
        discount_factor=0.75,
        promo_days=None,
        initial_stock=120,
        restock_amount=80,
        holding_cost=0.15,
        seed=None,
    ):
        super().__init__(rng=seed)
        self.base_price = 50.0
        self.current_price = self.base_price
        self.cost = 20.0

        self.promo_frequency = promo_frequency
        self.promo_duration = promo_duration
        self.discount_factor = discount_factor
        self.promo_days = set(promo_days) if promo_days is not None else None

        self.stock = initial_stock
        self.restock_amount = restock_amount
        self.holding_cost = holding_cost

        self.day = 0
        self.total_margin = 0.0
        self.last_promo_day = -999

        for _ in range(n_agents):
            val = self.random.normalvariate(52, 8)
            alpha = self.random.uniform(0.05, 0.25)
            patience = self.random.uniform(0.1, 0.8)
            cooldown_days = self.random.randint(5, 15)
            ConsumerAgent(self, val, alpha, patience, cooldown_days)

        self.datacollector = mesa.DataCollector(
            model_reporters={
                "Margin": "total_margin",
                "Sales": lambda m: sum(a.bought_today for a in m.agents),
                "Stock": "stock",
                "AvgRefPrice": lambda m: sum(a.ref_price for a in m.agents) / len(m.agents),
            }
        )

    def _is_promo_day(self):
        # Se forem passados dias específicos (ex.: descontos não periódicos), usa essa lista
        if self.promo_days is not None:
            if self.day in self.promo_days:
                self.last_promo_day = self.day
            return (self.day - self.last_promo_day) < self.promo_duration

        # Caso contrário, usa frequência periódica com janela de duração
        if self.promo_frequency > 0 and self.day % self.promo_frequency == 0:
            self.last_promo_day = self.day

        return (self.day - self.last_promo_day) < self.promo_duration

    def step(self):
        self.day += 1

        # Reposição diária de stock antes da abertura
        self.stock += self.restock_amount

        # Definição do preço do dia (janela promocional vs. preço base)
        if self._is_promo_day():
            self.current_price = round(self.base_price * self.discount_factor, 2)
        else:
            self.current_price = self.base_price

        # Ordem aleatória dos agentes e limitação pelo stock disponível
        agents_order = list(self.agents)
        self.random.shuffle(agents_order)

        daily_sales = 0
        for agent in agents_order:
            agent.step()
            if agent.bought_today == 1:
                if self.stock > 0:
                    self.stock -= 1
                    daily_sales += 1
                else:
                    # Sem stock disponível: anula a compra deste agente hoje
                    agent.bought_today = 0

        # Margem do dia: lucro bruto das vendas menos custo de armazenagem do stock restante
        gross_profit = daily_sales * (self.current_price - self.cost)
        stock_cost = self.stock * self.holding_cost
        self.total_margin += gross_profit - stock_cost

        self.datacollector.collect(self)