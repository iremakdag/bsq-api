#include "bsq.h"

static int	check_chars(t_map *map)
{
	if (!ft_is_printable(map->empty) || !ft_is_printable(map->obstacle))
		return (0);
	if (!ft_is_printable(map->full))
		return (0);
	if (map->empty == map->obstacle || map->empty == map->full)
		return (0);
	if (map->obstacle == map->full)
		return (0);
	return (1);
}

int	parse_header(char *basic_map, t_map *map)
{
	int	header_len;

	header_len = 0;
	while (basic_map[header_len] && basic_map[header_len] != '\n')
		header_len++;
	if (basic_map[header_len] != '\n' || header_len < 4)
		return (-1);
	map->empty = basic_map[header_len - 3];
	map->obstacle = basic_map[header_len - 2];
	map->full = basic_map[header_len - 1];
	if (!check_chars(map))
		return (-1);
	map->line = ft_parse_nbr(basic_map, header_len - 3);
	if (map->line <= 0)
		return (-1);
	return (header_len + 1);
}
