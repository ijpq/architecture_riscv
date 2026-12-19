int main(void)
{
    for (int x = 0; x <10e2; x++) 
    {
        int y = 0;
        y = (x & 1) == 0 ? y+1: y+2;
    }
    /* TODO: Write your code here */
    return 0;
}
