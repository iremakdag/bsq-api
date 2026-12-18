#include "bsq.h"

void	write_solve(t_map *map, t_square square)
{
	int	i;
	int	j;

	i = 0;
	while (i < map->line)
	{
		j = 0;
		while (j < map->col)
		{
			if (i >= square.x && j >= square.y
				&& i < square.x + square.size
				&& j < square.y + square.size)
				write(1, &map->full, 1);
			else
				write(1, &map->map[i][j], 1);
			j++;
		}
		write(1, "\n", 1);
		i++;
	}
}

void	print_error(void)
{
	ft_putstr("map error\n");
}
