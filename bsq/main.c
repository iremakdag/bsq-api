#include "bsq.h"

static void	free_all(char *basic_map, t_map *map)
{
	free(basic_map);
	free_map(map);
}

void	process_fd(int fd)
{
	char		*basic_map;
	t_map		map;
	t_square	best;
	int			body_start;

	map.map = NULL;
	basic_map = read_all(fd);
	if (!basic_map)
		return (print_error());
	body_start = parse_header(basic_map, &map);
	if (body_start == -1
		|| !validate_and_build_map(basic_map + body_start, &map))
	{
		free(basic_map);
		return (print_error());
	}
	best = find_square(&map);
	write_solve(&map, best);
	free_all(basic_map, &map);
}

static void	process_file(char *filename)
{
	int	fd;

	fd = open(filename, O_RDONLY);
	if (fd == -1)
		return (print_error());
	process_fd(fd);
	close(fd);
}

int	main(int argc, char **argv)
{
	int	i;

	if (argc == 1)
	{
		process_fd(0);
		return (0);
	}
	i = 1;
	while (i < argc)
	{
		process_file(argv[i]);
		if (i < argc - 1)
			write(1, "\n", 1);
		i++;
	}
	return (0);
}
