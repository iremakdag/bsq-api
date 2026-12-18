#include "bsq.h"

static int	check_line(char *line_start, t_map *map)
{
	int	col_index;

	col_index = 0;
	while (col_index < map->col)
	{
		if (line_start[col_index] != map->empty
			&& line_start[col_index] != map->obstacle)
			return (0);
		col_index++;
	}
	if (line_start[col_index] != '\n')
		return (0);
	return (1);
}

static char	*copy_row(char *line_start, int col_count)
{
	char	*row;
	int		i;

	row = malloc(sizeof(char) * (col_count + 1));
	if (!row)
		return (NULL);
	i = 0;
	while (i < col_count)
	{
		row[i] = line_start[i];
		i++;
	}
	row[i] = '\0';
	return (row);
}

static int	get_col_count(char *body)
{
	int	col_count;

	col_count = 0;
	while (body[col_count] && body[col_count] != '\n')
		col_count++;
	if (body[col_count] != '\n')
		return (0);
	return (col_count);
}

int	validate_and_build_map(char *body, t_map *map)
{
	int	row;
	int	position;

	map->col = get_col_count(body);
	if (map->col == 0)
		return (0);
	map->map = malloc(sizeof(char *) * (map->line + 1));
	if (!map->map)
		return (0);
	row = 0;
	position = 0;
	while (row < map->line)
	{
		map->map[row] = NULL;
		if (!check_line(body + position, map))
			return (free_map(map), 0);
		map->map[row] = copy_row(body + position, map->col);
		if (!map->map[row])
			return (free_map(map), 0);
		position += map->col + 1;
		row++;
	}
	map->map[row] = NULL;
	return (body[position] == '\0' || (free_map(map), 0));
}
