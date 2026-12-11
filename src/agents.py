import mesa


class ConsumerAgent(mesa.Agent):
    def __init__(self, model, base_value, alpha, patience, cooldown_days):
        super().__init__(model)
        self.base_value = base_value
        self.ref_price = 50.0
        self.alpha = alpha
        self.patience = patience
        self.cooldown_days = cooldown_days
        self.days_since_purchase = cooldown_days  # Começa pronto para comprar
        self.bought_today = 0

    def step(self):
        current_price = self.model.current_price
        self.days_since_purchase += 1

        # 1. Assimetria de Ganho vs. Perda (Prospect Theory)
        perceived_gain = self.ref_price - current_price
        if perceived_gain >= 0:
            reference_effect = 0.5 * perceived_gain
        else:
            reference_effect = 1.25 * perceived_gain  # Aversão à perda (lambda = 2.5x)

        utility = self.base_value - current_price + reference_effect

        # 2. Decisão com limite de frequência de compra (cooldown)
        can_buy = self.days_since_purchase >= self.cooldown_days
        is_full_price = current_price >= self.model.base_price

        if can_buy and utility > 0 and self.random.random() > (
            self.patience if is_full_price else 0
        ):
            self.bought_today = 1
            self.days_since_purchase = 0
        else:
            self.bought_today = 0

        # Atualização do preço de referência (memória adaptativa)
        self.ref_price = (
            self.alpha * current_price + (1 - self.alpha) * self.ref_price
        )