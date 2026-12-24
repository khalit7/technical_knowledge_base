from torch.utils.data import DataLoader, IterableDataset, get_worker_info


class Stream(IterableDataset):
    def __iter__(self):                        # hand out one after the other
        for n in range(6):                     # stands for lines that arrive
            yield n


class Shared(IterableDataset):
    def __iter__(self):
        me = get_worker_info()
        for n in range(6):
            if n % me.num_workers == me.id:    # every worker takes its own
                yield n


if __name__ == "__main__":
    for data in (Stream(), Shared()):
        loader = DataLoader(data, batch_size=2, num_workers=2)
        print([batch.tolist() for batch in loader])
