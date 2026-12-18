#include "bsq.h"

static int	count_obstacles(t_map *map)
{
	int	i;
	int	j;
	int	count;

	count = 0;
	i = 0;
	while (i < map->line)
	{
		j = 0;
		while (j < map->col)
		{
			if (map->map[i][j] == map->obstacle)
				count++;
			j++;
		}
		i++;
	}
	return (count);
}

t_point	*find_forbiden_point(t_map *map)
{
	int		i;
	int		j;
	int		k;
	t_point	*forbiden_point;

	forbiden_point = malloc((count_obstacles(map) + 1) * sizeof(t_point));
	if (!forbiden_point)
		return (NULL);
	k = 0;
	i = -1;
	while (++i < map->line)
	{
		j = -1;
		while (++j < map->col)
		{
			if (map->map[i][j] == map->obstacle)
			{
				forbiden_point[k].x = i;
				forbiden_point[k++].y = j;
			}
		}
	}
	forbiden_point[k].x = -1;
	return (forbiden_point);
}

int	is_in_forbiden_list(t_square square, t_point *forbiden_list)
{
	int	i;

	i = 0;
	while (forbiden_list[i].x != -1)
	{
		if (forbiden_list[i].x >= square.x && forbiden_list[i].y >= square.y)
		{
			if (forbiden_list[i].x < (square.x + square.size)
				&& forbiden_list[i].y < (square.y + square.size))
				return (0);
		}
		i++;
	}
	return (1);
}

static t_square	init_square(int x, int y, int size)
{
	t_square	square;

	square.x = x;
	square.y = y;
	square.size = size;
	return (square);
}

t_square	find_square(t_map *map)
{
	t_point		position;
	t_square	best;
	t_square	temp;
	t_point		*forbiden_point;

	best = init_square(0, 0, 0);
	forbiden_point = find_forbiden_point(map);
	position.x = -1;
	while (forbiden_point && ++position.x + best.size < map->line)
	{
		position.y = -1;
		while (++position.y + best.size < map->col)
		{
			temp = init_square(position.x, position.y, best.size + 1);
			while (position.x + temp.size <= map->line
				&& position.y + temp.size <= map->col
				&& is_in_forbiden_list(temp, forbiden_point))
			{
				best = temp;
				temp.size++;
			}
		}
	}
	return (free(forbiden_point), best);
}
