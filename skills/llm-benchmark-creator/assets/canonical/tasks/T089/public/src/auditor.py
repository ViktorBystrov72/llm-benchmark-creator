def certify(db,waves,clients):
    return dict(order=[call['id'] for wave in waves for call in wave],
        certain=[],possible=[],excluded=[],protect={},cost=0,ways=1)
