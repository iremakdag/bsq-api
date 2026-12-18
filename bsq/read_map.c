#include "bsq.h"

static int	grow_buf(t_buf *buf, int need)
{
	char	*new_data;
	int		new_capasity;
	int		i;

	new_capasity = buf->capasitty;
	while (buf->len + need + 1 > new_capasity)
		new_capasity *= 2;
	new_data = malloc(new_capasity);
	if (!new_data)
		return (0);
	i = 0;
	while (i < buf->len)
	{
		new_data[i] = buf->data[i];
		i++;
	}
	free(buf->data);
	buf->data = new_data;
	buf->capasitty = new_capasity;
	return (1);
}

static int	append_buf(t_buf *buf, char *chunk, int bytes_read)
{
	int	i;

	if (buf->len + bytes_read + 1 > buf->capasitty)
	{
		if (!grow_buf(buf, bytes_read))
			return (0);
	}
	i = 0;
	while (i < bytes_read)
	{
		buf->data[buf->len + i] = chunk[i];
		i++;
	}
	buf->len += bytes_read;
	return (1);
}

char	*read_all(int fd)
{
	t_buf	buf;
	char	chunk[4096];
	int		bytes_read;

	buf.capasitty = 4096;
	buf.len = 0;
	buf.data = malloc(buf.capasitty);
	if (!buf.data)
		return (NULL);
	bytes_read = read(fd, chunk, 4096);
	while (bytes_read > 0)
	{
		if (!append_buf(&buf, chunk, bytes_read))
			return (free(buf.data), NULL);
		bytes_read = read(fd, chunk, 4096);
	}
	if (bytes_read == -1)
		return (free(buf.data), NULL);
	buf.data[buf.len] = '\0';
	return (buf.data);
}
